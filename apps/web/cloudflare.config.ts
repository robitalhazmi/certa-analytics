import { bindings, defineConfig, defineWorker } from "cf/config";

export default defineConfig({
  worker: defineWorker({
    name: "certa-analytics-web",
    entrypoint: "vinext/server/fetch-handler",
    compatibilityDate: "2027-01-01",
    compatibilityFlags: ["nodejs_compat"],
    domains: ["certa.robitalhazmi.com"],
    assets: {
      htmlHandling: "none",
      notFoundHandling: "none",
      runWorkerFirst: ["/*", "!/_next/static/*", "!/*/_next/static/*"],
    },
    observability: {
      enabled: true,
      logs: { enabled: true },
      traces: { enabled: true, headSamplingRate: 0.05 },
      issues: { enabled: true },
    },
    env: {
      ASSETS: bindings.assets(),
    },
  }),
});
