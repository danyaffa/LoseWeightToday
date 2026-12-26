import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/protein-powder-australia`;

export const metadata: Metadata = {
  title: { absolute: "Herbalife Protein Products & Protein Snacks" },
  description: "Compare protein powders and shakes with help from Jaffa and Dan in Melbourne. Find the Australian catalogue and ordering information.",
  alternates: { canonical: pageUrl },
  openGraph: {
    title: "Herbalife Protein Products & Protein Snacks",
    description: "Compare protein powders and shakes with help from Jaffa and Dan in Melbourne. Find the Australian catalogue and ordering information.",
    url: pageUrl,
  },
};

const structuredData = buildLandingSchema({
  path: "/protein-powder-australia",
  pageName: "Herbalife Protein Products & Protein Snacks",
  breadcrumbLabel: "Protein Powder & Protein Shakes Australia",
  faqs: defaultFaqs,
  parentCrumb: HUB_PARENT,
});

export default function ProteinPowderPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Protein Powder & Protein Shakes Australia"
        h1="Protein Powder & Protein Shakes Australia"
        intro="Looking for protein powder or protein shakes in Australia? Herbalife offers protein products for people seeking convenient nutritional support alongside a balanced diet and active lifestyle. Jaffa and Dan Leffler, Herbalife Independent Members in Melbourne, can help you compare available options and order through GoHerbalife."
        trackingPrefix="protein_powder_australia"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[LANDING_PAGE_LINKS.formula1, LANDING_PAGE_LINKS.sportsNutrition, LANDING_PAGE_LINKS.vitamins]}
      />
    </>
  );
}
