"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useCallback, useEffect, useMemo, useRef, useState, type ComponentType, type ReactNode } from "react";
import { ChartIcon, ChipIcon, CloseIcon, FileIcon, KeyIcon, SearchIcon, ShieldIcon, SlidersIcon, UserIcon, UsersIcon } from "@/components/icons";
import AnalyticsPage from "@/components/settings/analytics";
import KeysPage from "@/components/settings/api";
import AuditPage from "@/components/settings/audit";
import DocumentsPage from "@/components/settings/files";
import GeneralSettings from "@/components/settings/general";
import ModelsPage from "@/components/settings/models";
import PolicyPage from "@/components/settings/policy";
import UsersPage from "@/components/settings/users";
import { useAuth } from "@/lib/auth";
import type { Role } from "@/lib/types";

/** Settings open as a dialog over the current page (`?settings=<tab>`), so the chat stays behind it. */
export type SettingsTab = "general" | "files" | "api" | "analytics" | "users" | "audit" | "policy" | "models";

interface TabDef {
  id: SettingsTab;
  label: string;
  icon: ReactNode;
  page: ComponentType;
  roles?: Role[];
  group?: "Admin";
  keywords: string;
}

const TABS: TabDef[] = [
  { id: "general", label: "General", icon: <UserIcon size={17} />, page: GeneralSettings, keywords: "profile theme appearance light dark access role budget" },
  { id: "files", label: "Files", icon: <FileIcon size={17} />, page: DocumentsPage, keywords: "documents upload pdf ocr label confidential public" },
  { id: "api", label: "API", icon: <KeyIcon size={17} />, page: KeysPage, keywords: "keys sr- developer router endpoint quickstart" },
  { id: "analytics", label: "Analytics", icon: <ChartIcon size={17} />, page: AnalyticsPage, keywords: "cost spend usage latency local share charts" },
  { id: "users", label: "Users", icon: <UsersIcon size={17} />, page: UsersPage, roles: ["superadmin", "admin"], group: "Admin", keywords: "accounts roles permission confidential cloud" },
  { id: "audit", label: "Audit", icon: <ShieldIcon size={17} />, page: AuditPage, roles: ["superadmin", "admin"], group: "Admin", keywords: "confidential log privacy blocked allowed" },
  { id: "policy", label: "Policy", icon: <SlidersIcon size={17} />, page: PolicyPage, roles: ["superadmin", "admin"], group: "Admin", keywords: "privacy router routing floor reward retention learner rollback" },
  { id: "models", label: "Models", icon: <ChipIcon size={17} />, page: ModelsPage, roles: ["superadmin"], group: "Admin", keywords: "tiers local cheap strong provider key calibrate card" },
];

/** The address of the current page with the settings dialog open on `tab`. */
export function useSettingsHref() {
  const pathname = usePathname();
  const params = useSearchParams();
  return useCallback(
    (tab: SettingsTab = "general") => {
      const next = new URLSearchParams(params.toString());
      next.set("settings", tab);
      return `${pathname}?${next.toString()}`;
    },
    [pathname, params],
  );
}

export function SettingsDialog() {
  const { user } = useAuth();
  const params = useSearchParams();
  const pathname = usePathname();
  const router = useRouter();
  const [query, setQuery] = useState("");
  const panel = useRef<HTMLDivElement>(null);

  const requested = params.get("settings");
  const allowed = useMemo(() => TABS.filter((t) => !t.roles || (user && t.roles.includes(user.role))), [user]);
  const active = allowed.find((t) => t.id === requested) ?? allowed[0];
  const open = requested !== null;

  const go = useCallback(
    (tab: SettingsTab | null) => {
      const next = new URLSearchParams(params.toString());
      if (tab) next.set("settings", tab);
      else next.delete("settings");
      const qs = next.toString();
      router.replace(qs ? `${pathname}?${qs}` : pathname, { scroll: false });
    },
    [params, pathname, router],
  );

  useEffect(() => {
    if (!open) return;
    setQuery("");
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && go(null);
    window.addEventListener("keydown", onKey);
    panel.current?.focus();
    return () => window.removeEventListener("keydown", onKey);
  }, [open, go]);

  if (!open || !active) return null;

  const q = query.trim().toLowerCase();
  const shown = q ? allowed.filter((t) => `${t.label} ${t.keywords}`.toLowerCase().includes(q)) : allowed;
  const Page = active.page;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-0 backdrop-blur-[2px] sm:p-6"
      onMouseDown={(e) => e.target === e.currentTarget && go(null)}
    >
      <div
        ref={panel}
        tabIndex={-1}
        role="dialog"
        aria-modal="true"
        aria-labelledby="settings-title"
        className="flex h-full w-full max-w-6xl flex-col overflow-hidden border-slate-200 bg-slate-50 shadow-2xl outline-none sm:h-[min(88vh,860px)] sm:rounded-2xl sm:border"
      >
        <header className="flex shrink-0 items-center justify-between border-b border-slate-200 px-5 py-3.5">
          <h1 id="settings-title" className="text-[17px] font-semibold text-slate-900">
            Settings
          </h1>
          <button className="icon-btn" onClick={() => go(null)} aria-label="Close settings" title="Close">
            <CloseIcon />
          </button>
        </header>

        <div className="flex min-h-0 flex-1 flex-col md:flex-row">
          <nav className="flex shrink-0 flex-col gap-1 border-b border-slate-200 p-3 md:w-64 md:border-b-0 md:border-r">
            <label className="relative mb-2 block">
              <SearchIcon size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
              <input
                className="input pl-9"
                placeholder="Search"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                aria-label="Search settings"
              />
            </label>
            <div className="thin-scroll flex gap-1 overflow-x-auto md:flex-col md:overflow-y-auto md:overflow-x-visible">
              {shown.map((t, i) => (
                <div key={t.id} className="contents md:block">
                  {t.group && (i === 0 || shown[i - 1].group !== t.group) && (
                    <div className="hidden md:block">
                      <div className="mx-2 my-2 border-t border-slate-200" />
                      <div className="px-3 pb-1 pt-1 text-xs font-medium text-slate-500">{t.group}</div>
                    </div>
                  )}
                  <button
                    onClick={() => go(t.id)}
                    className={`flex w-full shrink-0 items-center gap-3 whitespace-nowrap rounded-lg px-3 py-2 text-left text-[14.5px] transition ${
                      t.id === active.id ? "bg-slate-100 font-medium text-slate-900" : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                    }`}
                    aria-current={t.id === active.id ? "page" : undefined}
                  >
                    <span className={t.id === active.id ? "text-brand-600" : "text-slate-500"}>{t.icon}</span>
                    {t.label}
                  </button>
                </div>
              ))}
              {shown.length === 0 && <p className="px-3 py-2 text-sm text-slate-500">No match</p>}
            </div>
          </nav>

          <section className="thin-scroll min-h-0 min-w-0 flex-1 overflow-y-auto px-5 py-6 sm:px-8" aria-label={active.label}>
            <Page key={active.id} />
          </section>
        </div>
      </div>
    </div>
  );
}
