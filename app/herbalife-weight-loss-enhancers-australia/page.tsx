import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-weight-loss-enhancers-australia`;
const title = "Herbalife Weight Loss Enhancers Price List Australia";
const description =
  "Herbalife weight loss enhancer products available through GoHerbalife - metabolism support, cravings control and healthier snack alternatives, with support from Jaffa and Dan Leffler, Herbalife Independent Members in Melbourne.";

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: pageUrl },
  openGraph: { title, description, url: pageUrl },
  robots: { index: false, follow: false, googleBot: { index: false, follow: false } },
};

const structuredData = buildLandingSchema({
  path: "/herbalife-weight-loss-enhancers-australia",
  pageName: title,
  breadcrumbLabel: "Weight Loss Enhancers Australia",
  faqs: defaultFaqs,
});

export default function WeightLossEnhancersPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Weight Loss Enhancers Australia"
        h1={title}
        intro="Herbalife weight loss enhancer products are designed to support metabolism, help manage cravings and provide healthier snack alternatives to empty calories, as part of a balanced diet. Lose Weight Today helps Australian customers choose suitable products and order through the official GoHerbalife platform."
        trackingPrefix="herbalife_weight_loss_enhancers_australia"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[LANDING_PAGE_LINKS.weightManagement, LANDING_PAGE_LINKS.formula1, LANDING_PAGE_LINKS.sportsNutrition]}
      />
    </>
  );
}
