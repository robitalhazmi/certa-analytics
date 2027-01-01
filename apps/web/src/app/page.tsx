import { BarChart3, FileSpreadsheet, Radio, ShieldCheck } from "lucide-react";
import { getTranslations } from "next-intl/server";

import { HealthStatusCard } from "@/components/health-status-card";
import { LanguageToggle } from "@/components/language-toggle";
import { ThemeToggle } from "@/components/theme-toggle";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default async function HomePage() {
  const tBrand = await getTranslations("brand");
  const tHero = await getTranslations("hero");
  const tRoadmap = await getTranslations("roadmap");
  const tFooter = await getTranslations("footer");

  const roadmapCards = [
    {
      key: "phase1",
      icon: Radio,
      badge: tRoadmap("phase1.badge"),
      title: tRoadmap("phase1.title"),
      description: tRoadmap("phase1.description"),
    },
    {
      key: "phase2",
      icon: FileSpreadsheet,
      badge: tRoadmap("phase2.badge"),
      title: tRoadmap("phase2.title"),
      description: tRoadmap("phase2.description"),
    },
    {
      key: "phase3",
      icon: BarChart3,
      badge: tRoadmap("phase3.badge"),
      title: tRoadmap("phase3.title"),
      description: tRoadmap("phase3.description"),
    },
  ] as const;

  return (
    <div className="flex min-h-screen flex-col">
      <header className="sticky top-0 z-10 border-b border-border bg-card/85 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3.5 sm:px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-primary-foreground shadow-xs">
              <ShieldCheck className="h-5 w-5" aria-hidden="true" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-base font-semibold tracking-tight text-foreground">
                  {tBrand("name")}
                </span>
                <Badge variant="secondary" className="hidden sm:inline-flex">
                  {tBrand("phaseBadge")}
                </Badge>
              </div>
              <p className="hidden text-xs text-muted-foreground md:block">
                {tBrand("tagline")}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <LanguageToggle />
            <ThemeToggle />
          </div>
        </div>
      </header>

      <main className="mx-auto flex w-full max-w-6xl flex-1 flex-col gap-8 px-4 py-8 sm:px-6 sm:py-10">
        <section className="space-y-4">
          <h1 className="text-3xl font-bold tracking-tight text-foreground sm:text-4xl">
            {tHero("title")}
          </h1>
          <p className="max-w-3xl text-base leading-relaxed text-muted-foreground">
            {tHero("subtitle")}
          </p>
          <div className="flex flex-wrap gap-2 pt-1">
            <Badge variant="secondary">{tHero("stackPills.frontend")}</Badge>
            <Badge variant="secondary">{tHero("stackPills.backend")}</Badge>
            <Badge variant="secondary">{tHero("stackPills.memory")}</Badge>
            <Badge variant="secondary">{tHero("stackPills.bilingual")}</Badge>
          </div>
        </section>

        <section aria-label={tBrand("phaseBadge")}>
          <HealthStatusCard />
        </section>

        <section className="space-y-4">
          <div>
            <h2 className="text-xl font-semibold tracking-tight text-foreground">
              {tRoadmap("sectionTitle")}
            </h2>
            <p className="text-sm text-muted-foreground">
              {tRoadmap("sectionSubtitle")}
            </p>
          </div>

          <div className="grid gap-4 md:grid-cols-3">
            {roadmapCards.map((item) => {
              const Icon = item.icon;
              return (
                <Card key={item.key}>
                  <CardHeader>
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-accent text-accent-foreground">
                        <Icon className="h-4 w-4" aria-hidden="true" />
                      </div>
                      <Badge variant="secondary">{item.badge}</Badge>
                    </div>
                    <CardTitle className="pt-2 text-base">{item.title}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <CardDescription className="leading-relaxed">
                      {item.description}
                    </CardDescription>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </section>
      </main>

      <footer className="border-t border-border bg-card/60">
        <div className="mx-auto max-w-6xl px-4 py-4 text-xs text-muted-foreground sm:px-6">
          {tFooter("note")}
        </div>
      </footer>
    </div>
  );
}
