import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-canberra-online`;
const title = "Buy Herbalife in Canberra Online";

export const metadata: Metadata = {
  title: { absolute: title },
  description:
    "Buy Herbalife in Canberra Online from Jaffa and Dan Leffler, Herbalife Independent Members. Order Formula 1 shakes, protein and nutrition products for delivery across Canberra and the ACT.",
  alternates: { canonical: pageUrl },
  openGraph: {
    title,
    description:
      "Buy Herbalife in Canberra Online from Jaffa and Dan Leffler, Herbalife Independent Members. Order Formula 1 shakes, protein and nutrition products for delivery across Canberra and the ACT.",
    url: pageUrl,
  },
};

const structuredData = buildLandingSchema({
  path: "/herbalife-canberra-online",
  pageName: title,
  breadcrumbLabel: "Canberra",
  faqs: [
    {
      question: "Do you deliver Herbalife products to Canberra?",
      answer:
        "Yes. Jaffa and Dan Leffler are Herbalife Independent Members based in Melbourne, and ship Herbalife products Australia-wide online, including to Canberra and the Australian Capital Territory (ACT). If you're searching for Herbalife distributors in Canberra, ACT, Jaffa and Dan can be contacted directly online.",
    },
    ...defaultFaqs,
  ],
  parentCrumb: HUB_PARENT,
});

export default function HerbalifeCanberraOnlinePage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Canberra"
        h1={title}
        intro="Order Herbalife products online for delivery to Canberra and the Australian Capital Territory. Jaffa and Dan Leffler, Herbalife Independent Members based in Melbourne, help customers choose the right products and order through the official GoHerbalife catalogue, with Australia-wide shipping."
        trackingPrefix="herbalife_canberra_online"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[
          { label: "Buy Herbalife in Melbourne Online", description: "Local assistance in Melbourne plus Australia-wide online ordering.", href: "/herbalife-distributors-melbourne" },
          { label: "Buy Herbalife in Sydney Online", description: "Order Herbalife products online for delivery to Sydney and New South Wales.", href: "/herbalife-sydney-online" },
          { label: "Buy Herbalife in Brisbane Online", description: "Order Herbalife products online for delivery to Brisbane and Queensland.", href: "/herbalife-brisbane-online" },
          { label: "Buy Herbalife in Perth Online", description: "Order Herbalife products online for delivery to Perth and Western Australia.", href: "/herbalife-perth-online" },
          { label: "Buy Herbalife Online Australia-Wide", description: "Herbalife delivery to every Australian state and territory.", href: "/herbalife-australia-online" },
          LANDING_PAGE_LINKS.formula1,
        ]}
      />
    </>
  );
}
