import { timingSafeEqual } from "crypto";
import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";
import { ready } from "@/lib/db";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const INACTIVE_STATUSES = new Set([
  "DECOMMISSIONED",
  "RETIRED",
  "INACTIVE",
  "ARCHIVED",
  "DELETED",
]);

interface VmRecordRow {
  id: number;
  data: Record<string, unknown> | null;
  updated_at: Date | string | null;
}

interface InternalServerSpecs {
  os: string;
  os_version: string;
  cpu_core: string;
  ram_gb: string;
  storage_gb: string;
  app_version: string;
  db_version: string;
}

interface InternalServerItem {
  external_id: string;
  server_name: string;
  hostname: string | null;
  ip_address: string | null;
  server_type: string | null;
  category: string | null;
  location_name: string | null;
  app_name: string | null;
  status: string;
  is_active: boolean;
  updated_at: string | null;
  specs: InternalServerSpecs;
}

function isAuthorized(providedKey: string | null, expectedKey: string): boolean {
  if (!providedKey) {
    return false;
  }

  const providedBuffer = Buffer.from(providedKey, "utf8");
  const expectedBuffer = Buffer.from(expectedKey, "utf8");

  if (providedBuffer.length !== expectedBuffer.length) {
    return false;
  }

  return timingSafeEqual(providedBuffer, expectedBuffer);
}

function readString(data: Record<string, unknown>, key: string): string {
  const value = data[key];
  if (value === null || value === undefined) {
    return "";
  }
  return String(value).trim();
}

function readNullableString(
  data: Record<string, unknown>,
  key: string
): string | null {
  const value = readString(data, key);
  return value === "" ? null : value;
}

function toIsoTimestamp(value: Date | string | null): string | null {
  if (!value) {
    return null;
  }
  const date = value instanceof Date ? value : new Date(value);
  return Number.isNaN(date.getTime()) ? null : date.toISOString();
}

function mapVmRecordToInternalServer(row: VmRecordRow): InternalServerItem {
  const data: Record<string, unknown> =
    row.data && typeof row.data === "object" ? row.data : {};

  const serverId = readString(data, "server_id");
  const application = readString(data, "application");
  const serverName = serverId || application || `Server #${row.id}`;
  const rawType = readString(data, "vm_state");
  const rawStatus = readString(data, "system_status");
  const status = rawStatus ? rawStatus.toUpperCase() : "UP";

  return {
    external_id: String(row.id),
    server_name: serverName,
    hostname: serverId || null,
    ip_address: readNullableString(data, "ip"),
    server_type: rawType ? rawType.toUpperCase() : null,
    category: readNullableString(data, "category"),
    location_name: readNullableString(data, "lokasi_server"),
    app_name: application || null,
    status,
    is_active: !INACTIVE_STATUSES.has(status),
    updated_at: toIsoTimestamp(row.updated_at),
    specs: {
      os: readString(data, "os"),
      os_version: readString(data, "os_version"),
      cpu_core: readString(data, "cpu_core"),
      ram_gb: readString(data, "ram_gb"),
      storage_gb: readString(data, "storage_gb"),
      app_version: readString(data, "app_version"),
      db_version: readString(data, "db_version"),
    },
  };
}

export async function GET(request: NextRequest) {
  const expectedKey = (process.env.INTERNAL_SYNC_API_KEY ?? "").trim();

  if (!expectedKey) {
    return NextResponse.json(
      { ok: false, error: "Internal sync API key is not configured" },
      { status: 503, headers: { "Cache-Control": "no-store" } }
    );
  }

  const providedKey = request.headers.get("x-internal-api-key");
  if (!isAuthorized(providedKey, expectedKey)) {
    return NextResponse.json(
      { ok: false, error: "Unauthorized" },
      { status: 401, headers: { "Cache-Control": "no-store" } }
    );
  }

  try {
    const pool = await ready();
    const { rows } = await pool.query<VmRecordRow>(
      "SELECT id, data, updated_at FROM vm_records ORDER BY id ASC"
    );

    const servers = rows.map(mapVmRecordToInternalServer);

    return NextResponse.json(
      {
        ok: true,
        synced_at: new Date().toISOString(),
        total: servers.length,
        servers,
      },
      { status: 200, headers: { "Cache-Control": "no-store" } }
    );
  } catch (error) {
    console.error("Failed to fetch internal servers list:", error);
    return NextResponse.json(
      { ok: false, error: "Failed to query inventory database" },
      { status: 500, headers: { "Cache-Control": "no-store" } }
    );
  }
}
