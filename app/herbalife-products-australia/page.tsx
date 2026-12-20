import type { Metadata } from "next";
import Link from "next/link";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { buildLandingSchema, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = "https://www.loseweighttoday.com.au/herbalife-products-australia";

export const metadata: Metadata = {
  title: "Nutrition Products Australia | Shop Shakes, Protein & Vitamins",
  description:
    "Buy nutrition products in Australia with Jaffa and Dan Leffler, Independent Nutrition Members in Melbourne. Browse shakes, protein, vitamins and supplements.",
  alternates: { canonical: pageUrl },
  openGraph: {
    title: "Nutrition Products Australia | Shop Shakes, Protein & Vitamins",
    description:
      "Buy nutrition products in Australia with Jaffa and Dan Leffler, Independent Nutrition Members in Melbourne.",
    url: pageUrl,
  },
};

const categories = [
  LANDING_PAGE_LINKS.formula1,
  LANDING_PAGE_LINKS.protein,
  LANDING_PAGE_LINKS.vitamins,
  LANDING_PAGE_LINKS.weightManagement,
  LANDING_PAGE_LINKS.sportsNutrition,
  LANDING_PAGE_LINKS.currentOffers,
  LANDING_PAGE_LINKS.delivery,
  LANDING_PAGE_LINKS.wellnessEvaluation,
];

const structuredData = buildLandingSchema({
  path: "/herbalife-products-australia",
  pageName: "Nutrition Products Australia | Shop Shakes, Protein & Vitamins",
  breadcrumbLabel: "Nutrition Products Australia",
  faqs: defaultFaqs,
});

export default function HerbalifeProductsAustraliaPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Nutrition Products Australia"
        h1="Nutrition Products Australia"
        intro="Looking to buy Herbalife products in Australia? Lose Weight Today is operated by Jaffa and Dan Leffler, Herbalife Independent Members based in Melbourne. We help customers across Australia explore Herbalife shakes, protein products, vitamins, supplements and weight-management products through the official GoHerbalife platform."
        trackingPrefix="herbalife_products_australia"
      >
        <section className="py-14 bg-gray-50">
          <div className="max-w-5xl mx-auto px-4">
            <h2 className="font-heading text-2xl md:text-3xl font-bold text-gray-900 mb-8">Shop by category</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {categories.map((cat) => (
                <Link
                  key={cat.href}
                  href={cat.href}
                  className="bg-white rounded-xl p-6 shadow-sm hover:shadow-lg transition-shadow border border-gray-100 group"
                >
                  <h3 className="font-heading font-bold text-lg text-gray-900 group-hover:text-herbalife-green transition-colors mb-2">
                    {cat.label}
                  </h3>
                  <p className="text-gray-600 text-sm">{cat.description}</p>
                </Link>
              ))}
            </div>
          </div>
        </section>
      </ShopLandingPage>
    </>
  );
}
