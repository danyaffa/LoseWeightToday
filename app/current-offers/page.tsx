import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/current-offers`;

export const metadata: Metadata = {
  title: "Current Member Offers Australia",
  description: "Learn how to sign in to the Australian shop to check which member offers are available to your account.",
  alternates: { canonical: pageUrl },
  openGraph: {
    title: "Current Member Offers Australia",
    description: "Learn how to sign in to the Australian shop to check which member offers are available to your account.",
    url: pageUrl,
  },
};

const structuredData = buildLandingSchema({
  path: "/current-offers",
  pageName: "Current Member Offers Australia",
  breadcrumbLabel: "Current Member Offers Australia",
  faqs: defaultFaqs,
  parentCrumb: HUB_PARENT,
});

export default function CurrentOffersPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Current Member Offers Australia"
        h1="Current Member Offers Australia"
        intro="Current Herbalife offers, member pricing and promotions are available through the official GoHerbalife platform. Create an account or log in to view the deals currently available to you. Lose Weight Today is operated by Jaffa and Dan Leffler, Herbalife Independent Members in Melbourne."
        trackingPrefix="current_offers"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[LANDING_PAGE_LINKS.delivery, LANDING_PAGE_LINKS.hub, LANDING_PAGE_LINKS.formula1]}
      />
    </>
  );
}
