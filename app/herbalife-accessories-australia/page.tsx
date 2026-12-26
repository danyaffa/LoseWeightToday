import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-accessories-australia`;
const title = "Herbalife Accessories Price List Australia";
const description =
  "Herbalife shakers, bottles and membership accessories available through GoHerbalife, with support from Jaffa and Dan Leffler, Herbalife Independent Members in Melbourne.";

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: pageUrl },
  openGraph: { title, description, url: pageUrl },
  robots: { index: false, follow: false, googleBot: { index: false, follow: false } },
};

const structuredData = buildLandingSchema({
  path: "/herbalife-accessories-australia",
  pageName: title,
  breadcrumbLabel: "Accessories Australia",
  faqs: defaultFaqs,
});

export default function AccessoriesPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Accessories Australia"
        h1={title}
        intro="Herbalife shakers, bottles and other membership accessories help make everyday use of your nutrition products more convenient. Lose Weight Today helps Australian customers choose suitable accessories and order through the official GoHerbalife platform."
        trackingPrefix="herbalife_accessories_australia"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[LANDING_PAGE_LINKS.formula1, LANDING_PAGE_LINKS.protein, LANDING_PAGE_LINKS.wellnessEvaluation]}
      />
    </>
  );
}
