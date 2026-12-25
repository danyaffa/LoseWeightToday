"use client";

import Link from "next/link";
import Image from "next/image";
import { TrackedPhoneLink } from "@/components/TrackedLink";
import { trackCTAClick, trackProductClick, trackExternalLink, trackPhoneClick } from "@/lib/gtag";

const productCategories = [
  {
    title: "Daily Nutrition",
    description: "Formula 1 shakes, multivitamins & everyday nutrition essentials.",
    href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/3201",
    icon: "\u{1F964}",
  },
  {
    title: "Programs",
    description: "Quickstart, Advanced & Ultimate weight management programs.",
    href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/699",
    icon: "\u{1F4CB}",
  },
  {
    title: "Weight Management",
    description: "Herbal teas, protein powders & targeted nutrition supplements.",
    href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/3223",
    icon: "\u2696\uFE0F",
  },
  {
    title: "Sports Nutrition",
    description: "Herbalife24 sports range for energy, performance & recovery.",
    href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/3325",
    icon: "\u{1F3C3}",
  },
  {
    title: "Supplements",
    description: "Aloe concentrate, fibre complex & targeted nutrition.",
    href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/3222",
    icon: "\u{1F48A}",
  },
];

const topSellers = [
  { name: "Formula 1 French Vanilla", description: "Nutritional Shake Mix 560g", href: "https://weight-loss-shakes.goherbalife.com/Catalog/Product/Details/en-AU/0141" },
  { name: "Formula 1 Dutch Chocolate", description: "Nutritional Shake Mix 560g", href: "https://weight-loss-shakes.goherbalife.com/Catalog/Product/Details/en-AU/0142" },
  { name: "Quickstart Program", description: "Complete weight management starter kit", href: "https://weight-loss-shakes.goherbalife.com/Catalog/Product/Details/en-AU/2072" },
  { name: "Cell-U-Loss", description: "90 Tablets for water balance support", href: "https://weight-loss-shakes.goherbalife.com/Catalog/Product/Details/en-AU/0111" },
  { name: "Instant Herbal Beverage", description: "Low-calorie tea mix \u2013 Original", href: "https://weight-loss-shakes.goherbalife.com/Catalog/Product/Details/en-AU/0106" },
  { name: "Liftoff Energy", description: "Effervescent energy supplement", href: "https://weight-loss-shakes.goherbalife.com/Catalog/Product/Details/en-AU/2871" },
];

const whyHerbalife = [
  { title: "Global Leader", description: "Herbalife has been a global nutrition leader for over 40 years, operating in 90+ countries." },
  { title: "Quality Focused", description: "Products developed with input from scientists and nutrition experts worldwide." },
  { title: "4.8M Shakes Daily", description: "Over 4.8 million Herbalife shakes are consumed every day around the world." },
  { title: "Personalised Coaching", description: "Get a free wellness evaluation and personalised nutrition plan from your local distributor." },
];

export default function HomePageClient() {
  return (
    <>
      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-herbalife-green to-green-800 text-white">
        <div className="max-w-7xl mx-auto px-4 py-20 md:py-32 flex flex-col items-center text-center">
          <Image
            src="/Logo.png"
            alt="Jaffa and Dan Leffler, Herbalife Independent Members"
            width={1197}
            height={315}
            priority
            className="h-16 md:h-20 w-auto mb-8"
          />
          <h1 className="font-heading text-4xl md:text-6xl font-bold leading-tight mb-6">
            Your Journey to a<br />
            <span className="text-herbalife-orange">Healthier You</span> Starts Here
          </h1>
          <p className="text-lg md:text-xl text-green-100 max-w-2xl mb-8">
            Personalised weight-management coaching, quality Herbalife nutrition products, and ongoing
            support from Jaffa and Dan Leffler, Herbalife Independent Members based in Melbourne,
            Australia. Walk-in locally or shop online Australia-wide — 7 days a week.
          </p>
          <div className="flex flex-col sm:flex-row gap-4">
            <Link
              href="/contact"
              className="bg-herbalife-orange hover:bg-orange-600 text-white px-8 py-3 rounded-full font-semibold text-lg transition-colors"
              onClick={() => trackCTAClick("hero_start_your_journey", "/contact")}
            >
              Start Your Journey
            </Link>
            <a
              href="https://weight-loss-shakes.goherbalife.com/Catalog/Home/Index/en-AU"
              target="_blank"
              rel="noopener noreferrer"
              className="border-2 border-white hover:bg-white hover:text-herbalife-green text-white px-8 py-3 rounded-full font-semibold text-lg transition-colors"
              onClick={() => trackCTAClick("hero_shop_products", "https://weight-loss-shakes.goherbalife.com")}
            >
              Shop Products
            </a>
          </div>
        </div>
      </section>

      {/* Tap to Call Banner */}
      <section className="py-10 bg-white">
        <div className="max-w-2xl mx-auto px-4">
          <TrackedPhoneLink className="flex flex-col items-center justify-center gap-3 border-2 border-gray-200 rounded-2xl py-6 px-8 hover:border-herbalife-green hover:shadow-md transition-all text-center">
            <span className="font-heading text-2xl md:text-3xl font-extrabold text-herbalife-green">
              <span className="block">Australia products price list</span>{" "}
              <span className="block">Herbalife Independent Distributor – Price List</span>
            </span>
            <span className="flex items-center justify-center gap-4">
              <svg className="w-10 h-10 text-gray-800 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
              </svg>
              <span className="font-heading text-3xl md:text-4xl font-extrabold text-gray-900">Tap to Call Now</span>
            </span>
          </TrackedPhoneLink>
          <p className="mt-3 text-center text-lg font-semibold text-gray-900">
            For Herbalife Price List{" "}
            <a className="text-green-800 underline underline-offset-4" href="https://weight-loss-shakes.goherbalife.com/Account/Register/Index/en-AU?returnUrl=https://weight-loss-shakes.goherbalife.com/Catalog/Home/Index/en-AU">Register</a>
            {" "}or{" "}
            <TrackedPhoneLink className="text-green-800 underline underline-offset-4">Call</TrackedPhoneLink>
          </p>
          <p className="text-sm text-gray-500 text-center mt-3">On mobile, tap to call. On a computer, dial 0478 965 828.</p>
        </div>
      </section>

      {/* Protein Nutrition Section */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="bg-gradient-to-br from-green-50 to-white rounded-2xl p-8 md:p-12 border border-green-100 shadow-sm">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-10 items-center">
              <div>
                <h2 className="font-heading text-2xl md:text-3xl font-bold text-gray-900 mb-2">
                  <span className="italic text-herbalife-green">Protein every day</span> is part of a balanced diet that helps maintain <span className="text-red-600">muscle</span>
                </h2>
                <p className="text-gray-800 text-lg font-semibold mt-4 mb-4">
                  When you eat less, getting enough protein matters — protein contributes to the maintenance of muscle mass.
                </p>
                <p className="text-gray-600 mb-4">
                  <strong>Talk to your doctor</strong> before changing your diet if you have a medical condition or take any medication.
                </p>
                <p className="text-gray-600 mb-4">
                  Your body needs protein every day — especially when appetite decreases or eating patterns change.
                </p>
                <p className="text-gray-800 font-semibold italic mb-6">
                  Our easy-to-use Herbalife protein products help you get the protein you need, as part of a balanced diet and active lifestyle.
                </p>
                <div className="flex flex-col sm:flex-row gap-3 items-start">
                  <a
                    href="https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/3201"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-block bg-herbalife-green hover:bg-green-700 text-white px-8 py-3 rounded-full font-semibold transition-colors"
                    onClick={() => trackCTAClick("explore_nutrition_products", "https://weight-loss-shakes.goherbalife.com")}
                  >
                    Explore Nutrition Products
                  </a>
                  <a
                    href="https://www.youtube.com/watch?v=bdgxQIUVyvs"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-block border-2 border-herbalife-green text-herbalife-green hover:bg-herbalife-green hover:text-white px-8 py-3 rounded-full font-semibold transition-colors"
                    onClick={() => trackExternalLink("https://www.youtube.com/watch?v=bdgxQIUVyvs", "Watch Nutrition Video")}
                  >
                    Watch Nutrition Video
                  </a>
                </div>
              </div>
              <div className="flex justify-center">
                <Image
                  src="/seven-ways.png"
                  alt="7 Ways to Consume Formula 1 Shake Mix — Pancakes, Shake, Waffles, Muffin, Energy Bites, Oats, Shake Bowl"
                  width={1026}
                  height={1546}
                  className="rounded-xl w-full max-w-lg h-auto"
                />
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Product Categories */}
      <section id="products" className="py-16 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="font-heading text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Our Product Range
            </h2>
            <p className="text-gray-600 text-lg max-w-2xl mx-auto">
              Quality Herbalife nutrition products for every aspect of your health and wellness journey.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {productCategories.map((cat) => (
              <a
                key={cat.href}
                href={cat.href}
                target="_blank"
                rel="noopener noreferrer"
                className="bg-white rounded-xl p-6 shadow-sm hover:shadow-lg transition-shadow border border-gray-100 group"
                onClick={() => trackProductClick(cat.title)}
              >
                <div className="text-4xl mb-4">{cat.icon}</div>
                <h3 className="font-heading font-bold text-xl text-gray-900 group-hover:text-herbalife-green transition-colors mb-2">
                  {cat.title}
                </h3>
                <p className="text-gray-600 text-sm">{cat.description}</p>
              </a>
            ))}
          </div>
        </div>
      </section>

      {/* Top Sellers */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="font-heading text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Our Top Sellers
            </h2>
            <p className="text-gray-600 text-lg">
              The most popular Herbalife products loved by our clients.
            </p>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {topSellers.map((product) => (
              <a
                key={product.name}
                href={product.href}
                target="_blank"
                rel="noopener noreferrer"
                className="bg-gray-50 rounded-xl p-6 border border-gray-100 hover:border-herbalife-green hover:shadow-lg transition-all group"
                onClick={() => trackProductClick(product.name)}
              >
                <div className="w-full h-40 bg-green-50 rounded-lg flex items-center justify-center mb-4">
                  <span className="text-herbalife-green font-heading font-bold text-sm text-center px-4">
                    {product.name}
                  </span>
                </div>
                <h3 className="font-heading font-semibold text-gray-900 group-hover:text-herbalife-green transition-colors mb-1">{product.name}</h3>
                <p className="text-gray-500 text-sm">{product.description}</p>
              </a>
            ))}
          </div>
          <div className="text-center mt-8">
            <a
              href="https://weight-loss-shakes.goherbalife.com/Catalog/Home/Index/en-AU"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-block bg-herbalife-orange hover:bg-orange-600 text-white px-8 py-3 rounded-full font-semibold transition-colors"
              onClick={() => trackCTAClick("browse_all_products", "https://weight-loss-shakes.goherbalife.com")}
            >
              Browse All Products
            </a>
          </div>
        </div>
      </section>

      {/* Why Herbalife */}
      <section className="py-16 bg-herbalife-green text-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="font-heading text-3xl md:text-4xl font-bold mb-4">
              Why Choose Lose Weight Today?
            </h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {whyHerbalife.map((item) => (
              <div key={item.title} className="text-center">
                <div className="w-16 h-16 bg-white/20 rounded-full flex items-center justify-center mx-auto mb-4">
                  <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <h3 className="font-heading font-bold text-lg mb-2">{item.title}</h3>
                <p className="text-green-100 text-sm">{item.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Be Your Own Boss */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="bg-gradient-to-r from-herbalife-orange to-orange-500 rounded-2xl p-8 md:p-12 text-white">
            <div className="max-w-3xl mx-auto text-center">
              <h2 className="font-heading text-3xl md:text-4xl font-bold mb-4">
                Be Your Own Boss
              </h2>
              <p className="text-lg text-orange-100 mb-6">
                Join us as a Herbalife Independent Distributor. Enjoy discounted products, earn retail
                profit, and build a flexible business around your lifestyle. 90-day money-back guarantee
                on membership.
              </p>
              <Link
                href="/business-opportunity"
                className="inline-block bg-white text-herbalife-orange hover:bg-gray-100 px-8 py-3 rounded-full font-semibold transition-colors"
                onClick={() => trackCTAClick("be_your_own_boss_learn_more", "/business-opportunity")}
              >
                Learn More
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Gold Standard / Support */}
      <section className="py-16 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="font-heading text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Our Gold Standard Commitment
            </h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-herbalife-green" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h3 className="font-heading font-bold text-lg mb-2">Low Startup Cost</h3>
              <p className="text-gray-600 text-sm">
                Start your Herbalife business with a low-cost membership pack. No large upfront investment required.
              </p>
            </div>
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-herbalife-green" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                </svg>
              </div>
              <h3 className="font-heading font-bold text-lg mb-2">Money-Back Guarantee</h3>
              <p className="text-gray-600 text-sm">
                Full refund policy on products and a 90-day money-back guarantee on your membership if you change your mind.
              </p>
            </div>
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-herbalife-green" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
              </div>
              <h3 className="font-heading font-bold text-lg mb-2">Full Support</h3>
              <p className="text-gray-600 text-sm">
                Personalised plans, meal plans, training videos, and ongoing coaching from Jaffa and Dan.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-16 bg-white">
        <div className="max-w-4xl mx-auto px-4 text-center">
          <h2 className="font-heading text-3xl md:text-4xl font-bold text-gray-900 mb-4">
            Ready to Start?
          </h2>
          <p className="text-gray-600 text-lg mb-8">
            Contact us today for a free wellness evaluation and personalised nutrition plan.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href="/contact"
              className="bg-herbalife-green hover:bg-green-700 text-white px-8 py-3 rounded-full font-semibold text-lg transition-colors"
              onClick={() => trackCTAClick("ready_to_start_contact", "/contact")}
            >
              Contact Us
            </Link>
            <a
              href="tel:0478965828"
              className="border-2 border-herbalife-green text-herbalife-green hover:bg-herbalife-green hover:text-white px-8 py-3 rounded-full font-semibold text-lg transition-colors"
              onClick={() => trackPhoneClick()}
            >
              Call 0478 965 828
            </a>
          </div>
        </div>
      </section>
    </>
  );
}
