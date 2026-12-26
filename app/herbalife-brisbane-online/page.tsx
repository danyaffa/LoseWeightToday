import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-brisbane-online`;
const title = "Buy Herbalife in Brisbane Online";

export const metadata: Metadata = {
  title: { absolute: title },
  description:
    "Buy Herbalife in Brisbane Online from Jaffa and Dan Leffler, Herbalife Independent Members. Order Formula 1 shakes, protein and nutrition products for delivery across Brisbane and Queensland (QLD).",
  alternates: { canonical: pageUrl },
  openGraph: {
    title,
    description:
      "Buy Herbalife in Brisbane Online from Jaffa and Dan Leffler, Herbalife Independent Members. Order Formula 1 shakes, protein and nutrition products for delivery across Brisbane and Queensland (QLD).",
    url: pageUrl,
  },
};

const structuredData = buildLandingSchema({
  path: "/herbalife-brisbane-online",
  pageName: title,
  breadcrumbLabel: "Brisbane",
  faqs: [
    {
      question: "Do you deliver Herbalife products to Brisbane?",
      answer:
        "Yes. Jaffa and Dan Leffler are Herbalife Independent Members based in Melbourne, and ship Herbalife products Australia-wide online, including to Brisbane and the rest of Queensland (QLD). If you're searching for Herbalife distributors in Brisbane, Queensland, Jaffa and Dan can be contacted directly online.",
    },
    ...defaultFaqs,
  ],
  parentCrumb: HUB_PARENT,
});

export default function HerbalifeBrisbaneOnlinePage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Brisbane"
        h1={title}
        intro="Order Herbalife products online for delivery to Brisbane and anywhere in Queensland (QLD). Jaffa and Dan Leffler, Herbalife Independent Members based in Melbourne, help customers choose the right products and order through the official GoHerbalife catalogue, with Australia-wide shipping."
        trackingPrefix="herbalife_brisbane_online"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[
          { label: "Buy Herbalife in Melbourne Online", description: "Local assistance in Melbourne plus Australia-wide online ordering.", href: "/herbalife-distributors-melbourne" },
          { label: "Buy Herbalife in Sydney Online", description: "Order Herbalife products online for delivery to Sydney and New South Wales.", href: "/herbalife-sydney-online" },
          { label: "Buy Herbalife in Perth Online", description: "Order Herbalife products online for delivery to Perth and Western Australia.", href: "/herbalife-perth-online" },
          { label: "Buy Herbalife in Canberra Online", description: "Order Herbalife products online for delivery to Canberra and the ACT.", href: "/herbalife-canberra-online" },
          { label: "Buy Herbalife Online Australia-Wide", description: "Herbalife delivery to every Australian state and territory.", href: "/herbalife-australia-online" },
          LANDING_PAGE_LINKS.formula1,
        ]}
      />
    </>
  );
}
