const siteUrl = "https://www.loseweighttoday.com.au";

const LANDING_PAGES_LAST_UPDATED_ISO = "2026-10-31";
const LANDING_PAGES_LAST_UPDATED_DISPLAY = "October 31, 2026";

type Faq = { question: string; answer: string };

export function buildLandingSchema({
  path,
  pageName,
  breadcrumbLabel,
  faqs,
  productSchema,
  dateModified = LANDING_PAGES_LAST_UPDATED_ISO,
  parentCrumb,
}: {
  path: string;
  pageName: string;
  breadcrumbLabel: string;
  faqs: Faq[];
  productSchema?: Record<string, unknown>;
  dateModified?: string;
  parentCrumb?: { name: string; path: string };
}) {
  const pageUrl = `${siteUrl}${path}`;

  const breadcrumbItems = [{ "@type": "ListItem", position: 1, name: "Home", item: siteUrl }];
  if (parentCrumb) {
    breadcrumbItems.push({
      "@type": "ListItem",
      position: 2,
      name: parentCrumb.name,
      item: `${siteUrl}${parentCrumb.path}`,
    });
  }
  breadcrumbItems.push({
    "@type": "ListItem",
    position: breadcrumbItems.length + 1,
    name: breadcrumbLabel,
    item: pageUrl,
  });

  const graph: Record<string, unknown>[] = [
    {
      "@type": "WebPage",
      "@id": `${pageUrl}/#webpage`,
      url: pageUrl,
      name: pageName,
      dateModified,
      about: { "@id": `${siteUrl}/#organization` },
    },
    {
      "@type": "BreadcrumbList",
      itemListElement: breadcrumbItems,
    },
    {
      "@type": "FAQPage",
      mainEntity: faqs.map((faq) => ({
        "@type": "Question",
        name: faq.question,
        acceptedAnswer: { "@type": "Answer", text: faq.answer },
      })),
    },
  ];

  if (productSchema) graph.push(productSchema);

  return { "@context": "https://schema.org", "@graph": graph };
}

export const HUB_PARENT = { name: "Nutrition Products Australia", path: "/herbalife-products-australia" };

export const LANDING_PAGE_LINKS = {
  hub: { label: "Nutrition Products Australia", description: "Browse all nutrition product categories in one place.", href: "/herbalife-products-australia" },
  formula1: { label: "Meal-Replacement Shakes", description: "Meal-replacement shakes available in a range of flavours.", href: "/herbalife-formula-1-shakes-australia" },
  protein: { label: "Protein Products", description: "Protein shakes and supplements for everyday nutrition and active lifestyles.", href: "/protein-powder-australia" },
  vitamins: { label: "Vitamins & Supplements", description: "Daily nutrition, fibre, herbal teas and targeted supplements.", href: "/vitamins-and-supplements-australia" },
  weightManagement: { label: "Weight Management", description: "Programs and products designed to support balanced nutrition goals.", href: "/herbalife-weight-management-programs" },
  sportsNutrition: { label: "Sports Nutrition", description: "Products for training, hydration, energy and recovery support.", href: "/herbalife-sports-nutrition" },
  currentOffers: { label: "Current Offers", description: "Log in or create a GoHerbalife account to view available member offers.", href: "/current-offers" },
  delivery: { label: "Nutrition Product Delivery Australia", description: "How ordering, payment and delivery works through GoHerbalife.", href: "/herbalife-delivery-australia" },
  wellnessEvaluation: { label: "Free Wellness Evaluation", description: "Book a complimentary wellness evaluation and get personalised guidance.", href: "/wellness-evaluation" },
};

export { siteUrl, LANDING_PAGES_LAST_UPDATED_ISO, LANDING_PAGES_LAST_UPDATED_DISPLAY };
export type { Faq };
