import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-daily-nutrition-australia`;
const title = "Herbalife Products | Daily Nutrition";
const description =
  "Herbalife daily nutrition products available through GoHerbalife - everyday essentials for balanced nutrition, with support from Jaffa and Dan Leffler, Herbalife Independent Members in Melbourne.";

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: pageUrl },
  openGraph: { title, description, url: pageUrl },
  robots: { index: false, follow: false, googleBot: { index: false, follow: false } },
};

const structuredData = buildLandingSchema({
  path: "/herbalife-daily-nutrition-australia",
  pageName: title,
  breadcrumbLabel: "Daily Nutrition Australia",
  faqs: defaultFaqs,
});

export default function DailyNutritionPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Daily Nutrition Australia"
        h1={title}
        intro="Herbalife daily nutrition products are designed to be simple, everyday additions to a balanced diet. Lose Weight Today helps Australian customers choose suitable products and order through the official GoHerbalife platform."
        trackingPrefix="herbalife_daily_nutrition_australia"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[LANDING_PAGE_LINKS.vitamins, LANDING_PAGE_LINKS.formula1, LANDING_PAGE_LINKS.protein]}
      />
    </>
  );
}
