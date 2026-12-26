import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-energy-boosters-australia`;
const title = "Herbalife Energy Boosters Price List Australia";
const description =
  "Looking for Afresh? It isn't sold through the Australian Herbalife store, but Jaffa and Dan Leffler can recommend a comparable energy product available through GoHerbalife - natural energy support for busy days.";

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: pageUrl },
  openGraph: { title, description, url: pageUrl },
};

const structuredData = buildLandingSchema({
  path: "/herbalife-energy-boosters-australia",
  pageName: title,
  breadcrumbLabel: "Energy Boosters Australia",
  faqs: [
    {
      question: "Do you sell Herbalife Afresh in Australia?",
      answer:
        "Afresh Energy Drink Mix isn't available through the Australian Herbalife store. Instant Herbal Beverage is the closest Australian equivalent - see our Herbalife Afresh Australia page for details and flavours.",
    },
    ...defaultFaqs,
  ],
});

export default function EnergyBoostersPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Energy Boosters Australia"
        h1={title}
        intro="Looking for Afresh? It isn't sold through the Australian Herbalife store - Jaffa and Dan Leffler can recommend a comparable natural energy and focus product that is. These products are designed to give you a natural lift and support mental focus throughout the day, as part of a balanced diet and active lifestyle. Lose Weight Today helps Australian customers choose suitable products and order through the official GoHerbalife platform."
        trackingPrefix="herbalife_energy_boosters_australia"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[
          { label: "Herbalife Afresh Australia", description: "Looking for Afresh? See the closest Australian equivalent.", href: "/herbalife-afresh-australia" },
          LANDING_PAGE_LINKS.sportsNutrition,
          LANDING_PAGE_LINKS.formula1,
          LANDING_PAGE_LINKS.protein,
        ]}
      />
    </>
  );
}
