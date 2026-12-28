import type { Metadata } from "next";
import { TrackedExternalLink } from "@/components/TrackedLink";

const title = "Nutrition Products Price List for Australia";
const heading = "Nutrition Products Price List for Australia";
const description = "Browse nutrition programmes in Jaffa and Dan Leffler’s GoHerbalife shop. Learn how to register or log in for full pricing details.";
const url = "https://www.loseweighttoday.com.au/products-price-list";
const catalogue = "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/699";

export const metadata: Metadata = {
  title: { absolute: title },
  description,
  alternates: { canonical: url },
  openGraph: { title, description, url, type: "website" },
  twitter: { card: "summary", title, description },
  robots: { index: false, follow: false, googleBot: { index: false, follow: false } },
};

export default function ProductsPriceListPage() {
  return (
    <article className="mx-auto max-w-3xl px-4 py-12 sm:py-16">
      <p className="mb-4 font-semibold text-green-800">
        Jaffa and Dan Leffler · Herbalife Independent Distributors
      </p>
      <h1 className="font-heading text-3xl font-bold leading-tight text-gray-900 md:text-5xl">
        {heading}
      </h1>
      <p className="mt-6 text-lg text-gray-700">
        The link below opens the Programmes section of our Australian GoHerbalife shop in a new tab.
        You can browse the available kits there or choose Shop to explore other product categories.
      </p>
      <h2 className="mt-8 font-heading text-2xl font-bold text-gray-900">How to view full pricing</h2>
      <p className="mt-3 text-gray-700">
        Already have an account? Select <strong>Login</strong> in the shop.
        If this is your first visit, select <strong>Register to Shop</strong>.
        Check the product size, flavour and availability before ordering.
      </p>
      <TrackedExternalLink
        href={catalogue}
        trackingLabel="products_price_list_catalogue"
        className="mt-6 inline-block max-w-full rounded-lg bg-green-800 px-6 py-4 text-center font-bold text-white hover:bg-green-900 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4"
      >
        View Products &amp; Pricing
      </TrackedExternalLink>
      <p className="mt-5 text-sm text-gray-600">
        GoHerbalife handles registration, pricing and checkout. You do not need to enter your login details on this website.
      </p>
    </article>
  );
}
