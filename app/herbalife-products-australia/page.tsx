import type { Metadata } from "next";
import Link from "next/link";
import ShopLandingPage, { defaultFaqs } from "@/components/ShopLandingPage";
import { TrackedPhoneLink } from "@/components/TrackedLink";
import { buildLandingSchema, LANDING_PAGE_LINKS } from "@/lib/landingSchema";

const pageUrl = "https://www.loseweighttoday.com.au/herbalife-products-australia";

export const metadata: Metadata = {
  title: { absolute: "Herbalife Independent Distributors - Products, Prices & Catalogue" },
  description:
    "Buy Herbalife products in Australia with Jaffa and Dan Leffler, Herbalife Independent Members in Melbourne. Browse shakes, protein, vitamins and supplements.",
  alternates: { canonical: pageUrl },
  openGraph: {
    title: "Herbalife Independent Distributors - Products, Prices & Catalogue",
    description:
      "Buy Herbalife products in Australia with Jaffa and Dan Leffler, Herbalife Independent Members in Melbourne.",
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
  pageName: "Herbalife Independent Distributors - Products, Prices & Catalogue",
  breadcrumbLabel: "Herbalife Independent Distributors - Products, Prices & Catalogue",
  faqs: defaultFaqs,
});

export default function HerbalifeProductsAustraliaPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }} />
      <ShopLandingPage
        breadcrumbLabel="Herbalife Independent Distributors - Products, Prices & Catalogue"
        h1="Herbalife Independent Distributors - Products, Prices & Catalogue"
        intro="Looking to buy Herbalife products in Australia? Lose Weight Today is operated by Jaffa and Dan Leffler, Herbalife Independent Members based in Melbourne. We help customers across Australia explore Herbalife shakes, protein products, vitamins, supplements and weight-management products through the official GoHerbalife platform."
        trackingPrefix="herbalife_products_australia"
      >
        <section className="py-10 bg-white">
          <div className="max-w-2xl mx-auto px-4">
            <TrackedPhoneLink className="flex flex-col items-center justify-center gap-3 border-2 border-gray-200 rounded-2xl py-6 px-8 hover:border-herbalife-green hover:shadow-md transition-all text-center">
              <span className="font-heading text-2xl md:text-3xl font-extrabold text-herbalife-green">
                Herbalife Australasia products price list
              </span>
              <span className="flex items-center justify-center gap-4">
                <svg className="w-10 h-10 text-gray-800 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                </svg>
                <span className="font-heading text-3xl md:text-4xl font-extrabold text-gray-900">Tap to Call Now</span>
              </span>
            </TrackedPhoneLink>
            <p className="text-sm text-gray-500 text-center mt-3">On mobile, tap to call. On a computer, dial 0478 965 828.</p>
          </div>
        </section>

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
