"use client";

import { Globe } from "lucide-react";
import { useRouter } from "next/navigation";
import { useLocale, useTranslations } from "next-intl";
import { useTransition } from "react";

import { Button } from "@/components/ui/button";
import { LOCALE_COOKIE_NAME, type Locale } from "@/i18n/config";

export function LanguageToggle() {
  const locale = useLocale() as Locale;
  const t = useTranslations("controls");
  const router = useRouter();
  const [isPending, startTransition] = useTransition();

  const nextLocale: Locale = locale === "id" ? "en" : "id";

  function handleToggle(): void {
    document.cookie = `${LOCALE_COOKIE_NAME}=${nextLocale}; Path=/; Max-Age=31536000; SameSite=Lax`;
    startTransition(() => {
      router.refresh();
    });
  }

  return (
    <Button
      variant="outline"
      size="sm"
      onClick={handleToggle}
      disabled={isPending}
      aria-label={locale === "id" ? t("switchToEn") : t("switchToId")}
      title={locale === "id" ? t("switchToEn") : t("switchToId")}
    >
      <Globe className="h-4 w-4" aria-hidden="true" />
      <span className="font-semibold">
        {locale === "id" ? t("localeId") : t("localeEn")}
      </span>
      <span className="text-muted-foreground">/</span>
      <span className="text-muted-foreground">
        {nextLocale === "id" ? t("localeId") : t("localeEn")}
      </span>
    </Button>
  );
}
