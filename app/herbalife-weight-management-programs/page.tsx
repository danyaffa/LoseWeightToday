import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-weight-management-programs`;

export const metadata: Metadata = {
  title: "Herbalife Weight Management Programs Price List Australia",
  description:
    "Herbalife weight-management programs price list for Australia with Herbalife Independent Members in Melbourne. Learn how programs work and order through GoHerbalife.",
  alternates: { canonical: pageUrl },
  openGraph: {
    title: "Herbalife Weight Management Programs Price List Australia | Lose Weight Today",
    description:
      "Herbalife weight-management programs price list for Australia with Herbalife Independent Members in Melbourne.",
    url: pageUrl,
  },
};

const structuredData = buildLandingSchema({
  path: "/herbalife-weight-management-programs",
  pageName: "Herbalife Weight Management Programs Price List Australia | Lose Weight Today",
  breadcrumbLabel: "Weight Management Programs Australia",
  faqs: defaultFaqs,
  parentCrumb: HUB_PARENT,
});

export default function WeightManagementProgramsPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Weight Management Programs Australia"
        h1="Weight Management Programs Australia"
        intro="Herbalife weight-management programs combine nutrition products with guidance to support balanced eating habits and personal wellness goals. Lose Weight Today provides product information and support for customers in Melbourne and across Australia. Results vary and depend on individual circumstances, diet and activity levels."
        trackingPrefix="herbalife_weight_management_programs"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[LANDING_PAGE_LINKS.formula1, LANDING_PAGE_LINKS.currentOffers, LANDING_PAGE_LINKS.wellnessEvaluation]}
      />
    </>
  );
}
