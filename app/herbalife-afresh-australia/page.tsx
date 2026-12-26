import type { Metadata } from "next";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { TrackedExternalLink } from "@/components/TrackedLink";
import { buildLandingSchema, siteUrl, HUB_PARENT, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = `${siteUrl}/herbalife-afresh-australia`;
const title = "Herbalife Afresh Australia";
const description =
  "Herbalife Afresh Energy Drink Mix isn't sold in Australia. Jaffa and Dan Leffler recommend Instant Herbal Beverage (Peach, Original/Lemon and Cinnamon) as the closest Australian equivalent, available through GoHerbalife.";

const INSTANT_HERBAL_BEVERAGE_URL = "https://weight-loss-shakes.goherbalife.com/Catalog/Product/Details/en-AU/0190";

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: pageUrl },
  openGraph: { title, description, url: pageUrl },
};

const structuredData = buildLandingSchema({
  path: "/herbalife-afresh-australia",
  pageName: title,
  breadcrumbLabel: "Afresh Australia",
  faqs: [
    {
      question: "Is Herbalife Afresh available in Australia?",
      answer:
        "No. Afresh Energy Drink Mix is not sold through the Australian Herbalife store. Customers who ask Jaffa and Dan Leffler about Afresh are usually looking for a refreshing, natural energy boost - Instant Herbal Beverage is the closest Australian equivalent, available in Peach, Original/Lemon and Cinnamon.",
    },
    {
      question: "What flavours does Instant Herbal Beverage come in?",
      answer: "Instant Herbal Beverage is available in Peach, Original/Lemon and Cinnamon through the Australian GoHerbalife store.",
    },
    ...defaultFaqs,
  ],
  parentCrumb: HUB_PARENT,
});

export default function HerbalifeAfreshAustraliaPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Afresh Australia"
        h1={title}
        intro="Looking for Herbalife Afresh in Australia? It isn't sold through the Australian Herbalife store. Jaffa and Dan Leffler, Herbalife Independent Members based in Melbourne, recommend Instant Herbal Beverage as the closest Australian equivalent - a refreshing herbal drink available in Peach, Original/Lemon and Cinnamon flavours."
        trackingPrefix="herbalife_afresh_australia"
        parentLink={{ label: HUB_PARENT.name, href: HUB_PARENT.path }}
        relatedLinks={[LANDING_PAGE_LINKS.sportsNutrition, LANDING_PAGE_LINKS.formula1, LANDING_PAGE_LINKS.protein]}
      >
        <section className="py-14 bg-gray-50">
          <div className="max-w-4xl mx-auto px-4 text-center">
            <h2 className="font-heading text-2xl md:text-3xl font-bold text-gray-900 mb-4">
              The Australian equivalent: Instant Herbal Beverage
            </h2>
            <p className="text-gray-700 text-lg mb-6">
              Instant Herbal Beverage combines green and orange pekoe tea extracts for a natural energy
              lift and mental focus - available in Peach, Original/Lemon and Cinnamon through the
              official GoHerbalife store.
            </p>
            <TrackedExternalLink
              href={INSTANT_HERBAL_BEVERAGE_URL}
              trackingLabel="herbalife_afresh_australia_shop_instant_herbal_beverage"
              className="inline-block bg-herbalife-green hover:bg-green-700 text-white px-8 py-3 rounded-full font-semibold transition-colors"
            >
              Shop Instant Herbal Beverage
            </TrackedExternalLink>
          </div>
        </section>
      </ShopLandingPage>
    </>
  );
}
