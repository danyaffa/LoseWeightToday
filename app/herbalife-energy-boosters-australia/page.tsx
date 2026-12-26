import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-energy-boosters-australia`;
const title = "Herbalife Energy Boosters Price List Australia";
const description =
  "Herbalife energy and focus products available through GoHerbalife - natural energy support for busy days, with support from Jaffa and Dan Leffler, Herbalife Independent Members in Melbourne.";

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: pageUrl },
  openGraph: { title, description, url: pageUrl },
  robots: { index: false, follow: false, googleBot: { index: false, follow: false } },
};

const structuredData = buildLandingSchema({
  path: "/herbalife-energy-boosters-australia",
  pageName: title,
  breadcrumbLabel: "Energy Boosters Australia",
  faqs: defaultFaqs,
});

export default function EnergyBoostersPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Energy Boosters Australia"
        h1={title}
        intro="Herbalife energy and focus products are designed to give you a natural lift and support mental focus throughout the day, as part of a balanced diet and active lifestyle. Lose Weight Today helps Australian customers choose suitable products and order through the official GoHerbalife platform."
        trackingPrefix="herbalife_energy_boosters_australia"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[LANDING_PAGE_LINKS.sportsNutrition, LANDING_PAGE_LINKS.formula1, LANDING_PAGE_LINKS.protein]}
      />
    </>
  );
}
