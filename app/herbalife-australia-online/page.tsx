import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-australia-online`;
const title = "Buy Herbalife Online Australia-Wide";

export const metadata: Metadata = {
  title: { absolute: title },
  description:
    "Buy Herbalife Online Australia-Wide. Jaffa and Dan Leffler, Herbalife Independent Members based in Melbourne, deliver Herbalife products to Sydney, Melbourne, Brisbane, Perth, Adelaide, Canberra, Hobart, Darwin and every state and territory in Australia.",
  alternates: { canonical: pageUrl },
  openGraph: {
    title,
    description:
      "Buy Herbalife Online Australia-Wide. Jaffa and Dan Leffler, Herbalife Independent Members based in Melbourne, deliver Herbalife products to Sydney, Melbourne, Brisbane, Perth, Adelaide, Canberra, Hobart, Darwin and every state and territory in Australia.",
    url: pageUrl,
  },
};

const cityDeliveryFaqs = [
  {
    question: "Which Australian states and cities do you deliver Herbalife products to?",
    answer:
      "Jaffa and Dan Leffler ship Herbalife products online to every state and territory in Australia, including Sydney and New South Wales (NSW), Melbourne and Victoria (VIC), Brisbane and Queensland (QLD), Perth and Western Australia (WA), Adelaide and South Australia (SA), Canberra and the Australian Capital Territory (ACT), Hobart and Tasmania (TAS), and Darwin and the Northern Territory (NT).",
  },
  ...defaultFaqs,
];

const structuredData = buildLandingSchema({
  path: "/herbalife-australia-online",
  pageName: title,
  breadcrumbLabel: "Australia-Wide",
  faqs: cityDeliveryFaqs,
  parentCrumb: HUB_PARENT,
});

export default function HerbalifeAustraliaOnlinePage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Australia-Wide"
        h1={title}
        intro="Order Herbalife products online for delivery anywhere in Australia. Jaffa and Dan Leffler, Herbalife Independent Members based in Melbourne, ship Australia-wide — to Sydney and New South Wales (NSW), Melbourne and Victoria (VIC), Brisbane and Queensland (QLD), Perth and Western Australia (WA), Adelaide and South Australia (SA), Canberra and the Australian Capital Territory (ACT), Hobart and Tasmania (TAS), and Darwin and the Northern Territory (NT)."
        trackingPrefix="herbalife_australia_online"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[
          { label: "Buy Herbalife in Melbourne Online", description: "Local assistance in Melbourne plus Australia-wide online ordering.", href: "/herbalife-distributors-melbourne" },
          { label: "Buy Herbalife in Sydney Online", description: "Order Herbalife products online for delivery to Sydney and New South Wales.", href: "/herbalife-sydney-online" },
          { label: "Buy Herbalife in Brisbane Online", description: "Order Herbalife products online for delivery to Brisbane and Queensland.", href: "/herbalife-brisbane-online" },
          { label: "Buy Herbalife in Perth Online", description: "Order Herbalife products online for delivery to Perth and Western Australia.", href: "/herbalife-perth-online" },
          { label: "Buy Herbalife in Canberra Online", description: "Order Herbalife products online for delivery to Canberra and the ACT.", href: "/herbalife-canberra-online" },
          LANDING_PAGE_LINKS.formula1,
        ]}
      />
    </>
  );
}
