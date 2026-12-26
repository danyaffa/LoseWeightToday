import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/vitamins-and-supplements-australia`;

export const metadata: Metadata = {
  title: { absolute: "Herbalife Targeted Supplements | Herbalife Australia" },
  description: "Browse multivitamins, fibre supplements and herbal teas available in Australia. Get help choosing products and ordering online.",
  alternates: { canonical: pageUrl },
  openGraph: {
    title: "Herbalife Targeted Supplements | Herbalife Australia",
    description: "Browse multivitamins, fibre supplements and herbal teas available in Australia. Get help choosing products and ordering online.",
    url: pageUrl,
  },
};

const structuredData = buildLandingSchema({
  path: "/vitamins-and-supplements-australia",
  pageName: "Herbalife Targeted Supplements | Herbalife Australia",
  breadcrumbLabel: "Vitamins & Supplements Australia",
  faqs: defaultFaqs,
  parentCrumb: HUB_PARENT,
});

export default function VitaminsSupplementsPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Vitamins & Supplements Australia"
        h1="Vitamins & Supplements Australia"
        intro="Herbalife vitamins and supplements can support a balanced daily nutrition routine. Lose Weight Today helps Australian customers explore Herbalife supplement options, including multivitamins, fibre products, herbal teas and targeted nutrition products, with ordering through the official GoHerbalife platform."
        trackingPrefix="vitamins_and_supplements_australia"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[LANDING_PAGE_LINKS.protein, LANDING_PAGE_LINKS.weightManagement, LANDING_PAGE_LINKS.formula1]}
      />
    </>
  );
}
