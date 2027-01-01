"use client";

import { useQuery } from "@tanstack/react-query";
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Cpu,
  Database,
  HardDrive,
  RefreshCw,
  Server,
  XCircle,
} from "lucide-react";
import { useTranslations } from "next-intl";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { fetchApiHealth, getHealthEndpointUrl } from "@/lib/api";

export function HealthStatusCard() {
  const t = useTranslations("health");
  const endpointUrl = getHealthEndpointUrl();

  const { data, isLoading, isFetching, isError, error, refetch } = useQuery({
    queryKey: ["api-health"],
    queryFn: fetchApiHealth,
    refetchInterval: 30_000,
    retry: 1,
  });

  function renderStatusBadge() {
    if (isLoading) {
      return (
        <Badge variant="secondary">
          <Activity className="h-3.5 w-3.5 animate-pulse" aria-hidden="true" />
          {t("status.checking")}
        </Badge>
      );
    }
    if (isError || !data) {
      return (
        <Badge variant="destructive">
          <XCircle className="h-3.5 w-3.5" aria-hidden="true" />
          {t("status.unreachable")}
        </Badge>
      );
    }
    if (data.status === "ok") {
      return (
        <Badge variant="success">
          <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
          {t("status.ok")}
        </Badge>
      );
    }
    return (
      <Badge variant="warning">
        <AlertTriangle className="h-3.5 w-3.5" aria-hidden="true" />
        {t("status.degraded")}
      </Badge>
    );
  }

  const dbStatusLabel = data
    ? data.database.status === "connected"
      ? t("dbStatus.connected")
      : data.database.status === "disconnected"
        ? t("dbStatus.disconnected")
        : t("dbStatus.not_configured")
    : "—";

  const storageLabel = data
    ? data.storage_backend === "local"
      ? t("storageBackends.local")
      : data.storage_backend === "supabase"
        ? t("storageBackends.supabase")
        : data.storage_backend
    : "—";

  const memoryPct = data ? Math.min(100, Math.max(0, data.memory.utilization_pct)) : 0;

  return (
    <Card>
      <CardHeader className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-2.5">
            <CardTitle>{t("title")}</CardTitle>
            {renderStatusBadge()}
          </div>
          <CardDescription>{t("description")}</CardDescription>
          <p className="text-xs text-muted-foreground">
            <span className="font-medium">{t("endpointLabel")}:</span>{" "}
            <code className="rounded bg-muted px-1.5 py-0.5 font-mono text-foreground">
              {endpointUrl}
            </code>
          </p>
        </div>

        <Button
          variant="outline"
          size="sm"
          onClick={() => void refetch()}
          disabled={isFetching}
        >
          <RefreshCw
            className={`h-3.5 w-3.5 ${isFetching ? "animate-spin" : ""}`}
            aria-hidden="true"
          />
          {isFetching ? t("refreshing") : t("refresh")}
        </Button>
      </CardHeader>

      <CardContent>
        {isError ? (
          <div className="rounded-lg border border-red-200 bg-red-50/70 p-4 text-sm text-red-900 dark:border-red-900/60 dark:bg-red-950/40 dark:text-red-200">
            <p className="font-medium">{t("errorTitle")}</p>
            <p className="mt-1 text-xs opacity-90">{t("errorHint")}</p>
            {error instanceof Error ? (
              <p className="mt-2 font-mono text-xs opacity-80">{error.message}</p>
            ) : null}
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-lg border border-border bg-muted/40 p-4">
              <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground">
                <Server className="h-3.5 w-3.5" aria-hidden="true" />
                {t("metrics.appVersion")}
              </div>
              <p className="mt-2 text-base font-semibold text-foreground">
                {data ? `${data.app} v${data.version}` : "—"}
              </p>
              <p className="mt-1 text-xs text-muted-foreground">
                {t("metrics.environment")}:{" "}
                <span className="font-mono text-foreground">
                  {data?.environment ?? "—"}
                </span>
              </p>
            </div>

            <div className="rounded-lg border border-border bg-muted/40 p-4">
              <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground">
                <Database className="h-3.5 w-3.5" aria-hidden="true" />
                {t("metrics.database")}
              </div>
              <p className="mt-2 text-base font-semibold text-foreground">
                {dbStatusLabel}
              </p>
              <p className="mt-1 text-xs text-muted-foreground">
                {t("metrics.dbLatency")}:{" "}
                <span className="font-mono text-foreground">
                  {data?.database.latency_ms !== null &&
                  data?.database.latency_ms !== undefined
                    ? `${data.database.latency_ms} ms`
                    : "—"}
                </span>
              </p>
            </div>

            <div className="rounded-lg border border-border bg-muted/40 p-4">
              <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground">
                <Cpu className="h-3.5 w-3.5" aria-hidden="true" />
                {t("metrics.memory")}
              </div>
              <p className="mt-2 text-base font-semibold text-foreground">
                {data ? `${data.memory.rss_mb} MB` : "—"}
              </p>
              <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-secondary">
                <div
                  className="h-full rounded-full bg-primary transition-all"
                  style={{ width: `${memoryPct}%` }}
                />
              </div>
              <p className="mt-1 text-xs text-muted-foreground">
                {data
                  ? `${data.memory.utilization_pct}% · ${t("metrics.memoryCap", {
                      limit: data.memory.limit_mb,
                    })}`
                  : "—"}
              </p>
            </div>

            <div className="rounded-lg border border-border bg-muted/40 p-4">
              <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground">
                <HardDrive className="h-3.5 w-3.5" aria-hidden="true" />
                {t("metrics.storage")}
              </div>
              <p className="mt-2 text-base font-semibold text-foreground">
                {storageLabel}
              </p>
              <p className="mt-1 text-xs text-muted-foreground">
                {t("metrics.checkedAt")}:{" "}
                <span className="font-mono text-foreground">
                  {data
                    ? new Date(data.timestamp).toLocaleTimeString()
                    : "—"}
                </span>
              </p>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
