import type { Metadata } from "next";
import { Open_Sans, Montserrat } from "next/font/google";
import "./globals.css";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import GoogleAnalytics from "@/components/GoogleAnalytics";
import OpenAIAds from "@/components/OpenAIAds";

const openSans = Open_Sans({
  subsets: ["latin"],
  weight: ["300", "400", "500", "600", "700"],
  variable: "--font-open-sans",
  display: "swap",
});

const montserrat = Montserrat({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700", "800"],
  variable: "--font-montserrat",
  display: "swap",
});

export const metadata: Metadata = {
  metadataBase: new URL("https://www.loseweighttoday.com.au"),
  title: {
    default: "Lose Weight Today – Healthy Nutrition & Weight Management | Melbourne",
    template: "%s | Lose Weight Today",
  },
  description:
    "Jaffa and Dan Leffler, Independent Nutrition Members in Melbourne. Personalised weight-loss coaching, nutrition plans & quality nutrition products. Walk-in 7 days 9am-8pm. Call Jaffa 0478 965 828.",
  keywords: [
    "weight loss",
    "Melbourne",
    "nutrition",
    "protein shakes",
    "weight management",
    "independent nutrition member",
    "Caulfield North",
  ],
  authors: [{ name: "Jaffa and Dan Leffler" }],
  openGraph: {
    type: "website",
    locale: "en_AU",
    url: "https://www.loseweighttoday.com.au",
    siteName: "Lose Weight Today - Jaffa and Dan Leffler, Independent Nutrition Members",
    title: "Lose Weight Today – Healthy Nutrition & Weight Management",
    description:
      "Jaffa and Dan Leffler, Independent Nutrition Members in Melbourne. Personalised weight-loss coaching & quality nutrition products. Call 0478 965 828.",
  },
  twitter: {
    card: "summary_large_image",
    title: "Lose Weight Today – Healthy Nutrition & Weight Management",
    description:
      "Jaffa and Dan Leffler, Independent Nutrition Members in Melbourne. Personalised weight-loss coaching & quality nutrition products.",
  },
  robots: {
    index: true,
    follow: true,
  },
  alternates: {
    canonical: "https://www.loseweighttoday.com.au",
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-AU" className={`${openSans.variable} ${montserrat.variable}`}>
      <body className="antialiased">
        <GoogleAnalytics />
        <OpenAIAds />
        <Navbar />
        <main className="min-h-screen">{children}</main>
        <Footer />
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify({
              "@context": "https://schema.org",
              "@type": "LocalBusiness",
              "@id": "https://www.loseweighttoday.com.au/#organization",
              name: "Lose Weight Today - Jaffa and Dan Leffler, Independent Nutrition Members",
              alternateName: "Jaffa and Dan Leffler, Independent Nutrition Members Melbourne",
              description:
                "Jaffa and Dan Leffler, Independent Nutrition Members, offering quality nutrition products, personalised weight-loss coaching, and protein support across Melbourne and Australia.",
              url: "https://www.loseweighttoday.com.au",
              image: "https://www.loseweighttoday.com.au/Logo.png",
              logo: "https://www.loseweighttoday.com.au/Logo.png",
              telephone: "+61478965828",
              email: "leffleryd@gmail.com",
              address: {
                "@type": "PostalAddress",
                streetAddress: "23 Salisbury Street",
                addressLocality: "Caulfield North",
                addressRegion: "VIC",
                postalCode: "3161",
                addressCountry: "AU",
              },
              geo: {
                "@type": "GeoCoordinates",
                latitude: -37.882,
                longitude: 145.028,
              },
              openingHours: "Mo-Su 09:00-20:00",
              priceRange: "$$",
              areaServed: [
                { "@type": "City", name: "Melbourne" },
                { "@type": "Country", name: "Australia" },
              ],
              founder: [
                { "@type": "Person", name: "Jaffa Leffler" },
                { "@type": "Person", name: "Dan Leffler" },
              ],
              knowsAbout: [
                "Herbalife nutrition products",
                "Weight management coaching",
                "Protein nutrition",
              ],
              sameAs: [
                "https://www.facebook.com/Leffler.Dan.Yaffa",
                "https://t.me/YaffaDan",
              ],
            }),
          }}
        />
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify({
              "@context": "https://schema.org",
              "@type": "WebSite",
              "@id": "https://www.loseweighttoday.com.au/#website",
              url: "https://www.loseweighttoday.com.au/",
              name: "Lose Weight Today - Jaffa and Dan Leffler, Independent Nutrition Members",
              publisher: { "@id": "https://www.loseweighttoday.com.au/#organization" },
            }),
          }}
        />
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify([
              {
                "@context": "https://schema.org",
                "@type": "Service",
                name: "Personalised Weight-Loss Coaching",
                description:
                  "Free wellness evaluation and personalised nutrition plan, with ongoing coaching support from Jaffa and Dan Leffler, Independent Nutrition Members, in Melbourne.",
                provider: { "@id": "https://www.loseweighttoday.com.au/#organization" },
                areaServed: [
                  { "@type": "City", name: "Melbourne" },
                  { "@type": "Country", name: "Australia" },
                ],
                url: "https://www.loseweighttoday.com.au/contact",
              },
              {
                "@context": "https://schema.org",
                "@type": "Service",
                name: "Business Opportunity",
                description:
                  "Information and support for becoming an Independent Nutrition Member, including low-cost membership and a 90-day money-back guarantee.",
                provider: { "@id": "https://www.loseweighttoday.com.au/#organization" },
                areaServed: { "@type": "Country", name: "Australia" },
                url: "https://www.loseweighttoday.com.au/business-opportunity",
              },
            ]),
          }}
        />
      </body>
    </html>
  );
}
