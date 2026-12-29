import type { ReactNode } from "react";
import { redirect } from "next/navigation";
import { Nav } from "@/components/Nav";
import { getCurrentUser } from "@/lib/auth";
import { grafanaDashboardUrl } from "@/lib/grafana";

export const dynamic = "force-dynamic";

export default async function AppLayout({ children }: { children: ReactNode }) {
  const user = await getCurrentUser();
  if (!user) {
    redirect("/login");
  }

  return (
    <div className="app-workspace">
      <Nav
        role={user.role}
        userName={user.display_name || user.username}
        grafanaUrl={grafanaDashboardUrl()}
      />
      <div className="app-main">
        <main className="page">{children}</main>
      </div>
    </div>
  );
}
