import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-delivery-australia`;

export const metadata: Metadata = {
  title: "Nutrition Product Delivery Australia | Order Online",
  description:
    "Information about ordering nutrition products online for delivery across Australia through GoHerbalife, with support from Melbourne Independent Nutrition Members.",
  alternates: { canonical: pageUrl },
  openGraph: {
    title: "Nutrition Product Delivery Australia | Order Online | Lose Weight Today",
    description:
      "Information about ordering nutrition products online for delivery across Australia through GoHerbalife.",
    url: pageUrl,
  },
};

const structuredData = buildLandingSchema({
  path: "/herbalife-delivery-australia",
  pageName: "Nutrition Product Delivery Australia | Order Online | Lose Weight Today",
  breadcrumbLabel: "Nutrition Product Delivery Australia",
  faqs: defaultFaqs,
  parentCrumb: HUB_PARENT,
});

export default function DeliveryPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Nutrition Product Delivery Australia"
        h1="Nutrition Product Delivery Australia"
        intro="Customers across Australia can order Herbalife products online through the official GoHerbalife platform. Lose Weight Today provides product guidance and support, while orders, payment, shipping and fulfilment are handled through GoHerbalife."
        trackingPrefix="herbalife_delivery_australia"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[LANDING_PAGE_LINKS.currentOffers, LANDING_PAGE_LINKS.hub, LANDING_PAGE_LINKS.wellnessEvaluation]}
      />
    </>
  );
}
