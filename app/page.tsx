import type { Metadata } from "next";
import Link from "next/link";
import HomePageClient from "@/components/HomePageClient";
import { TrackedExternalLink } from "@/components/TrackedLink";

const catalogueUrl = "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/699";
const priceLinks = [
  { label: "Price List - Herbalife Independent Distributor", tracking: "price_list_first" },
  { label: "Herbalife Independent Distributor - Price List", tracking: "distributor_first" },
];

const siteUrl = "https://www.loseweighttoday.com.au";

const faqs = [
  {
    question: "What is Herbalife?",
    answer:
      "Herbalife is a global nutrition company operating in more than 90 countries, known for its Formula 1 meal-replacement shakes, protein products and wellness coaching. In Australia, Herbalife products are supplied through Herbalife Independent Members such as Jaffa and Dan Leffler.",
  },
  {
    question: "Is Herbalife available in Australia?",
    answer:
      "Yes. Herbalife products are available Australia-wide through Herbalife Independent Members. Jaffa and Dan Leffler are based in Caulfield North, Melbourne, and support customers locally and online across Australia.",
  },
  {
    question: "How do I buy Herbalife products in Australia?",
    showOrderingLinks: true,
    answer:
      "You can order Herbalife products online through the official Herbalife store linked from this website, with Australia-wide delivery, or contact Jaffa and Dan Leffler directly for local assistance in Melbourne.",
  },
  {
    question: "Where can I check the current Australian product price list?",
    answer:
      "Choose Shop Products to open the Australian catalogue. Select the product, flavour and pack size you want, then sign in for full pricing. If you need help finding an item, call Jaffa or Dan on 0478 965 828.",
    helpLink: { href: "/#products", label: "Browse nutrition products by category" },
  },
  {
    question: "Can I order in person in Melbourne?",
    answer:
      "Yes. Visit Jaffa and Dan at 23 Salisbury Street, Caulfield North, VIC 3161, between 9 am and 8 pm any day of the week. You can also order online for delivery across Australia.",
    helpLink: { href: "/contact", label: "Get directions and contact details" },
  },
  {
    question: "What Herbalife products are most popular in Australia?",
    answer:
      "Formula 1 shakes, protein powders and the Quickstart weight-management program are among the most popular Herbalife products ordered by customers across Australia.",
  },
];

const structuredData = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "WebPage",
      "@id": `${siteUrl}/#webpage`,
      url: siteUrl,
      name: "Lose Weight Today – Healthy Nutrition & Weight Management | Melbourne",
      dateModified: "2026-12-26",
      about: { "@id": `${siteUrl}/#organization` },
    },
    {
      "@type": "BreadcrumbList",
      itemListElement: [{ "@type": "ListItem", position: 1, name: "Home", item: siteUrl }],
    },
    {
      "@type": "FAQPage",
      mainEntity: faqs.map((faq) => ({
        "@type": "Question",
        name: faq.question,
        acceptedAnswer: { "@type": "Answer", text: faq.answer },
      })),
    },
  ],
};

export const metadata: Metadata = {
  title: { absolute: "Lose Weight Today – Healthy Nutrition & Weight Management | Melbourne" },
  description:
    "Buy Herbalife Products in Australia Online. Jaffa and Dan Leffler, Herbalife Independent Members based in Caulfield North, Melbourne, delivering Australia-wide to every state and territory — NSW, VIC, QLD, WA, SA, TAS, ACT and NT.",
  alternates: { canonical: "https://www.loseweighttoday.com.au" },
  openGraph: {
    title: "Lose Weight Today – Healthy Nutrition & Weight Management | Melbourne",
    description:
      "Buy Herbalife Products in Australia Online from Jaffa and Dan Leffler, Herbalife Independent Members based in Caulfield North, Melbourne, with local assistance and Australia-wide online ordering to NSW, VIC, QLD, WA, SA, TAS, ACT and NT.",
    url: "https://www.loseweighttoday.com.au",
  },
};

export default function HomePage() {
  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }}
      />
      <HomePageClient />
      <section className="py-16 bg-gray-50">
        <div className="max-w-4xl mx-auto px-4">
          <h2 className="font-heading text-3xl md:text-4xl font-bold text-gray-900 text-center mb-10">
            Ordering nutrition products in Australia
          </h2>
          <div className="space-y-5">
            {faqs.map((faq) => (
              <article key={faq.question} className="rounded-xl border border-gray-200 bg-white p-6">
                <h3 className="font-heading text-xl font-bold text-gray-900 mb-3">{faq.question}</h3>
                <p className="text-gray-700">{faq.answer}</p>
                {faq.helpLink && (
                  <Link href={faq.helpLink.href} className="mt-3 inline-block font-semibold text-blue-800 underline underline-offset-4">
                    {faq.helpLink.label}
                  </Link>
                )}
                {faq.showOrderingLinks && (
                  <ul className="mt-4 space-y-1 font-semibold text-blue-800">
                    <li>
                      <Link href="/about" className="inline-block py-2 underline underline-offset-4 hover:text-blue-950">
                        Herbalife Independent Distributor - Jaffa
                      </Link>
                    </li>
                    <li>
                      <Link href="/products-price-list" className="inline-block py-2 underline underline-offset-4 hover:text-blue-950">
                        Login to View Products &amp; Pricing
                      </Link>
                    </li>
                    <li>
                      <Link href="/contact" className="inline-block py-2 underline underline-offset-4 hover:text-blue-950">
                        Independent Nutrition Members Melbourne | Nutrition Products Australia
                      </Link>
                    </li>
                    {process.env.VERCEL_ENV === "preview" && priceLinks.map(({ label, tracking }) => (
                      <li key={tracking}>
                        <TrackedExternalLink
                          href={catalogueUrl}
                          trackingLabel={tracking}
                          className="inline-block py-2 underline underline-offset-4 hover:text-blue-950"
                        >
                          {label}
                        </TrackedExternalLink>
                      </li>
                    ))}
                  </ul>
                )}
              </article>
            ))}
          </div>
        </div>
      </section>
      <section className="border-t border-gray-100 bg-white py-10">
        <div className="max-w-5xl mx-auto px-4 text-center">
          <h2 className="font-heading text-2xl md:text-3xl font-bold text-gray-900 mb-3">
            Independent Nutrition Members Melbourne
          </h2>
          <p className="text-gray-600 max-w-3xl mx-auto mb-5">
            Jaffa and Dan Leffler are Herbalife Independent Members based in Caulfield North,
            Melbourne, with local contact and Australia-wide online ordering.
          </p>
          <Link
            href="/herbalife-distributors-melbourne"
            className="text-herbalife-green font-semibold hover:underline"
          >
            Independent Nutrition Members Melbourne — location, contact &amp; FAQs →
          </Link>
        </div>
      </section>
    </>
  );
}
