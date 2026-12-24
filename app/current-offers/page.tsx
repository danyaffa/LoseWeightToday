import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/current-offers`;

export const metadata: Metadata = {
  title: "Herbalife Current Offers Price List Australia",
  description:
    "See current Herbalife offers and price list through Lose Weight Today. Log in or create a GoHerbalife account to view available member pricing and promotions.",
  alternates: { canonical: pageUrl },
  openGraph: {
    title: "Herbalife Current Offers Price List Australia | Lose Weight Today",
    description:
      "See current Herbalife offers and price list through Lose Weight Today, operated by Jaffa and Dan Leffler, Herbalife Independent Members.",
    url: pageUrl,
  },
};

const structuredData = buildLandingSchema({
  path: "/current-offers",
  pageName: "Herbalife Current Offers Price List Australia | Lose Weight Today",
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
