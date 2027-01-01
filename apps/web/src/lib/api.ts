export interface DatabaseHealthResponse {
  status: "connected" | "disconnected" | "not_configured";
  configured: boolean;
  latency_ms: number | null;
  detail: string | null;
}

export interface MemoryUsageResponse {
  rss_mb: number;
  limit_mb: number;
  utilization_pct: number;
}

export interface HealthResponse {
  status: "ok" | "degraded";
  app: string;
  version: string;
  environment: string;
  timestamp: string;
  database: DatabaseHealthResponse;
  memory: MemoryUsageResponse;
  storage_backend: "local" | "supabase" | string;
}

export function getApiBaseUrl(): string {
  const configured = process.env.NEXT_PUBLIC_API_URL?.trim();
  const base = configured && configured.length > 0 ? configured : "http://localhost:8000";
  return base.replace(/\/+$/, "");
}

export function getHealthEndpointUrl(): string {
  return `${getApiBaseUrl()}/api/v1/health`;
}

export async function fetchApiHealth(): Promise<HealthResponse> {
  const response = await fetch(getHealthEndpointUrl(), {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(`HTTP ${response.status} ${response.statusText}`);
  }

  return (await response.json()) as HealthResponse;
}
