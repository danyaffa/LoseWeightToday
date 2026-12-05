import Image from "next/image";
import BusinessOpportunityForm from "@/components/BusinessOpportunityForm";
import { TrackedExternalLink } from "@/components/TrackedLink";

const benefits = [
  {
    title: "Discounted Products",
    description: "Purchase Herbalife products at discounted prices for your own personal use.",
  },
  {
    title: "Retail Profit",
    description: "Earn retail profit by selling Herbalife products directly to your customers.",
  },
  {
    title: "Commission & Bonuses",
    description: "Earn commission and bonuses by building your team and helping others succeed.",
  },
  {
    title: "No Minimum Orders",
    description: "No minimum spending requirements. Purchase products only when you want to.",
  },
  {
    title: "Mentorship & Training",
    description: "Receive full mentorship and training from Jaffa and Dan, Herbalife Independent Members.",
  },
  {
    title: "90-Day Money Back",
    description: "90-day money-back guarantee on your membership if you change your mind.",
  },
];

export default async function BusinessOpportunityPage({
  searchParams,
}: {
  searchParams: Promise<{ type?: string }>;
}) {
  const params = await searchParams;
  const registrationType = params.type === "preferred" || params.type === "member" ? params.type : "";
  const typeLabel = "Independent Herbalife Member";

  return (
    <>
      {/* Hero */}
      <section className="bg-gradient-to-br from-herbalife-orange to-orange-600 text-white py-16">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <h1 className="font-heading text-4xl md:text-5xl font-bold mb-4">
            Business Opportunity
          </h1>
          <p className="text-orange-100 text-lg max-w-2xl mx-auto">
            {registrationType
              ? `You're one step away from becoming a ${typeLabel}!`
              : "Become a Wellness & Nutrition Coach with Herbalife"}
          </p>
        </div>
      </section>

      {/* Why Reach Out */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <h2 className="font-heading text-3xl font-bold text-gray-900 mb-4">
            Why Reach Out? What to Expect?
          </h2>
          <p className="text-gray-600 text-lg max-w-2xl mx-auto mb-8">
            We&apos;re here to help you get started on your wellness journey with the right support and savings.
          </p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-4xl mx-auto mb-8">
            <div className="bg-gray-50 rounded-xl p-6 border border-gray-200">
              <h3 className="font-heading font-bold text-gray-900 mb-2">Interested in becoming a Preferred Customer</h3>
              <p className="text-gray-500 text-sm">Save up to 25% on Herbalife products</p>
            </div>
            <div className="bg-gray-50 rounded-xl p-6 border border-gray-200">
              <h3 className="font-heading font-bold text-gray-900 mb-2">Curious about nutrition products</h3>
              <p className="text-gray-500 text-sm">Get personalised product recommendations</p>
            </div>
            <div className="bg-gray-50 rounded-xl p-6 border border-gray-200">
              <h3 className="font-heading font-bold text-gray-900 mb-2">Looking for a business opportunity</h3>
              <p className="text-gray-500 text-sm">Flexible home-based wellness business</p>
            </div>
          </div>
          <p className="text-gray-500 text-sm max-w-2xl mx-auto">
            Expect a personal reply within 24 hours, step-by-step registration instructions,
            and access to exclusive offers and wellness tips.
          </p>
        </div>
      </section>

      {/* Benefits Grid */}
      <section className="py-16 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="font-heading text-3xl font-bold text-gray-900 mb-4">
              Why Become a Herbalife Member?
            </h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {benefits.map((benefit) => (
              <div key={benefit.title} className="bg-white rounded-xl p-6 border border-gray-100">
                <div className="w-14 h-14 bg-green-100 rounded-full flex items-center justify-center text-herbalife-green mb-4">
                  <svg className="w-7 h-7" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <h3 className="font-heading font-bold text-lg text-gray-900 mb-2">{benefit.title}</h3>
                <p className="text-gray-600 text-sm">{benefit.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Meet Our Wellness Educators */}
      <section className="py-16 bg-herbalife-green text-white">
        <div className="max-w-3xl mx-auto px-4 text-center">
          <h2 className="font-heading text-3xl font-bold mb-4">Meet Our Wellness Educators</h2>
          <p className="text-green-100 text-lg mb-6">
            Get to know Jaffa &amp; Dan and discover how we help people transform their health through
            personalised nutrition coaching, wellness education, and community support.
          </p>
          <TrackedExternalLink
            href="https://www.youtube.com/playlist?list=PLB3ZV-mBfQYyXcNczTG7oc9fffG9P97_P"
            trackingLabel="meet_wellness_educators"
            className="inline-block bg-white text-herbalife-green hover:bg-gray-100 px-8 py-3 rounded-full font-semibold transition-colors"
          >
            Meet Our Wellness Educators
          </TrackedExternalLink>
        </div>
      </section>

      {/* Registration Heading */}
      <section className="py-12 bg-white">
        <div className="max-w-2xl mx-auto px-4">
          <div className="bg-gradient-to-r from-herbalife-green to-green-700 rounded-2xl p-8 text-center text-white shadow-lg">
            <h2 className="font-heading text-2xl md:text-3xl font-bold mb-2">
              Registration Form
            </h2>
            <p className="text-green-100 text-lg">
              Become an Independent Herbalife Member
            </p>
          </div>
        </div>
      </section>

      <BusinessOpportunityForm registrationType={registrationType} />

      {/* Member Starter Pack */}
      <section className="py-16 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4">
          <div className="bg-white rounded-2xl p-8 md:p-12 shadow-sm border border-gray-100">
            <div className="max-w-3xl mx-auto text-center">
              <h2 className="font-heading text-3xl font-bold text-gray-900 mb-4">
                Herbalife Member Starter Pack
              </h2>
              <p className="text-gray-600 text-lg mb-6">
                Your membership pack includes a protein shake canister, shaker, spoon, and digital product catalogues
                to get you started on your journey.
              </p>
              <Image
                src="/Member-Pack.png"
                alt="Herbalife Member Starter Pack"
                width={991}
                height={571}
                className="mx-auto rounded-xl max-w-full h-auto"
              />
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
