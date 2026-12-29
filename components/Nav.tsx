"use client";

import { useEffect, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ThemeToggle } from "@/components/ThemeToggle";
import { logoutAction } from "@/lib/auth-actions";

const COLLAPSE_KEY = "vm-sidebar-collapsed";

function Icon({
  children,
  className = "sidebar-icon",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <svg
      className={className}
      viewBox="0 0 24 24"
      aria-hidden="true"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {children}
    </svg>
  );
}

function HomeIcon() {
  return (
    <Icon>
      <rect x="3" y="4" width="18" height="6" rx="1.5" />
      <rect x="3" y="14" width="18" height="6" rx="1.5" />
      <path d="M7 7h.01M7 17h.01" />
    </Icon>
  );
}

function MonitoringIcon() {
  return (
    <Icon>
      <path d="M22 12h-4l-3 7-6-14-3 7H2" />
    </Icon>
  );
}

function GrafanaIcon() {
  return (
    <Icon>
      <path d="M3 3v18h18" />
      <path d="M7 15l4-4 3 3 5-6" />
    </Icon>
  );
}

function ExternalIcon() {
  return (
    <Icon className="sidebar-ext-icon">
      <path d="M14 4h6v6" />
      <path d="M10 14 20 4" />
      <path d="M20 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h5" />
    </Icon>
  );
}

function ProjectIcon() {
  return (
    <Icon>
      <path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
    </Icon>
  );
}

function PlusSquareIcon() {
  return (
    <Icon>
      <rect x="3" y="3" width="18" height="18" rx="2.5" />
      <path d="M12 8v8M8 12h8" />
    </Icon>
  );
}

function ColumnsIcon() {
  return (
    <Icon>
      <rect x="3" y="4" width="18" height="16" rx="2" />
      <path d="M9 4v16M15 4v16" />
    </Icon>
  );
}

function UsersIcon() {
  return (
    <Icon>
      <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />
      <circle cx="9" cy="7" r="3.5" />
      <path d="M22 21v-2a4 4 0 0 0-3-3.87" />
      <path d="M16 3.13a3.5 3.5 0 0 1 0 6.75" />
    </Icon>
  );
}

function AccountIcon() {
  return (
    <Icon>
      <circle cx="12" cy="8" r="4" />
      <path d="M4 20a8 8 0 0 1 16 0" />
    </Icon>
  );
}

function SidebarToggleIcon() {
  return (
    <Icon>
      <rect x="3" y="4" width="18" height="16" rx="2" />
      <path d="M9 4v16" />
    </Icon>
  );
}

function MenuIcon() {
  return (
    <Icon>
      <path d="M4 7h16M4 12h16M4 17h16" />
    </Icon>
  );
}

function CloseIcon() {
  return (
    <Icon>
      <path d="M18 6 6 18M6 6l12 12" />
    </Icon>
  );
}

function LogoutIcon() {
  return (
    <Icon>
      <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
      <path d="M16 17l5-5-5-5" />
      <path d="M21 12H9" />
    </Icon>
  );
}

type NavProps = {
  role?: "admin" | "operator";
  userName?: string;
  grafanaUrl: string;
};

export function Nav({ role, userName, grafanaUrl }: NavProps) {
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    try {
      if (localStorage.getItem(COLLAPSE_KEY) === "1") {
        setCollapsed(true);
      }
    } catch {
      /* ignore */
    }
  }, []);

  useEffect(() => {
    setMobileOpen(false);
  }, [pathname]);

  function toggleCollapse() {
    setCollapsed((prev) => {
      const next = !prev;
      try {
        localStorage.setItem(COLLAPSE_KEY, next ? "1" : "0");
      } catch {
        /* ignore */
      }
      return next;
    });
  }

  const isAdmin = role === "admin";
  const homeActive =
    pathname === "/" ||
    pathname.startsWith("/edit/") ||
    pathname.startsWith("/hapus/");

  const initial = (userName?.trim()?.[0] ?? "U").toUpperCase();

  return (
    <>
      <div className="mobile-topbar">
        <button
          type="button"
          className="sidebar-icon-btn"
          onClick={() => setMobileOpen(true)}
          aria-label="Buka menu navigasi"
        >
          <MenuIcon />
        </button>
        <Link href="/" className="mobile-brand" aria-label="Kembali ke beranda">
          <Image
            src="/lrt-logo-white.png"
            alt="LRT Jabodebek"
            width={160}
            height={77}
            className="mobile-brand-logo"
            priority
          />
          <span className="mobile-brand-title">Inventory Server</span>
        </Link>
        <ThemeToggle />
      </div>

      {mobileOpen ? (
        <div
          className="sidebar-backdrop"
          onClick={() => setMobileOpen(false)}
          aria-hidden="true"
        />
      ) : null}

      <aside
        className={`sidebar${collapsed ? " is-collapsed" : ""}${
          mobileOpen ? " is-mobile-open" : ""
        }`}
        aria-label="Navigasi utama"
      >
        <div className="sidebar-head">
          <Link
            href="/"
            className="sidebar-brand"
            aria-label="Kembali ke beranda"
            title="Inventory Server"
          >
            <span className="sidebar-logo-wrap">
              <Image
                src="/lrt-logo-white.png"
                alt="LRT Jabodebek"
                width={360}
                height={174}
                className="sidebar-logo"
                priority
              />
            </span>
            <span className="sidebar-brand-copy">
              <span className="sidebar-kicker">Datacenter Ops</span>
              <strong>Inventory Server</strong>
            </span>
          </Link>

          <button
            type="button"
            className="sidebar-icon-btn sidebar-collapse-btn"
            onClick={toggleCollapse}
            aria-label={collapsed ? "Perluas sidebar" : "Kecilkan sidebar"}
            title={collapsed ? "Perluas sidebar" : "Kecilkan sidebar"}
          >
            <SidebarToggleIcon />
          </button>

          <button
            type="button"
            className="sidebar-icon-btn sidebar-close-btn"
            onClick={() => setMobileOpen(false)}
            aria-label="Tutup menu navigasi"
          >
            <CloseIcon />
          </button>
        </div>

        <nav className="sidebar-nav">
          <div className="sidebar-group">
            <span className="sidebar-group-label">Utama</span>
            <Link
              href="/"
              className={`sidebar-link${homeActive ? " active" : ""}`}
              title="Inventory VM"
            >
              <HomeIcon />
              <span className="sidebar-link-text">Inventory VM</span>
            </Link>
            <Link
              href="/monitoring"
              className={`sidebar-link${
                pathname.startsWith("/monitoring") ? " active" : ""
              }`}
              title="Monitoring"
            >
              <MonitoringIcon />
              <span className="sidebar-link-text">Monitoring</span>
            </Link>
            <a
              href={grafanaUrl}
              target="_blank"
              rel="noreferrer"
              className="sidebar-link"
              title="Buka dashboard Grafana"
            >
              <GrafanaIcon />
              <span className="sidebar-link-text">Grafana</span>
              <ExternalIcon />
            </a>
            <Link
              href="/progress"
              className={`sidebar-link${
                pathname.startsWith("/progress") ? " active" : ""
              }`}
              title="Project"
            >
              <ProjectIcon />
              <span className="sidebar-link-text">Project</span>
            </Link>
          </div>

          {isAdmin ? (
            <div className="sidebar-group">
              <span className="sidebar-group-label">Manajemen</span>
              <Link
                href="/tambah"
                className={`sidebar-link${
                  pathname === "/tambah" ? " active" : ""
                }`}
                title="Tambah VM"
              >
                <PlusSquareIcon />
                <span className="sidebar-link-text">Tambah VM</span>
              </Link>
              <Link
                href="/kolom"
                className={`sidebar-link${
                  pathname.startsWith("/kolom") ? " active" : ""
                }`}
                title="Kelola Kolom"
              >
                <ColumnsIcon />
                <span className="sidebar-link-text">Kelola Kolom</span>
              </Link>
              <Link
                href="/pengguna"
                className={`sidebar-link${
                  pathname.startsWith("/pengguna") ? " active" : ""
                }`}
                title="Pengguna"
              >
                <UsersIcon />
                <span className="sidebar-link-text">Pengguna</span>
              </Link>
            </div>
          ) : null}

          <div className="sidebar-group">
            <span className="sidebar-group-label">Pengaturan</span>
            <Link
              href="/akun"
              className={`sidebar-link${
                pathname.startsWith("/akun") ? " active" : ""
              }`}
              title="Akun"
            >
              <AccountIcon />
              <span className="sidebar-link-text">Akun</span>
            </Link>
          </div>
        </nav>

        <div className="sidebar-foot">
          {userName ? (
            <div className="sidebar-user" title={`${userName} (${role ?? "user"})`}>
              <span className="sidebar-avatar" aria-hidden="true">
                {initial}
              </span>
              <span className="sidebar-user-meta">
                <strong>{userName}</strong>
                <span>{role === "admin" ? "Administrator" : "Operator"}</span>
              </span>
            </div>
          ) : null}

          <div className="sidebar-foot-actions">
            <ThemeToggle />
            <form action={logoutAction} className="sidebar-logout-form">
              <button
                className="sidebar-foot-btn sidebar-logout-btn"
                type="submit"
                title="Keluar"
              >
                <LogoutIcon />
                <span className="sidebar-link-text">Keluar</span>
              </button>
            </form>
          </div>
        </div>
      </aside>
    </>
  );
}
