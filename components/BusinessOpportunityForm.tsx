"use client";

import { useState } from "react";
import { trackFormSubmission, trackBusinessOpportunitySignup, trackDownload } from "@/lib/gtag";
import { trackOpenAILeadCreated } from "@/lib/openaiAds";

const signUpUrl =
  "https://accounts.myherbalife.com/Account/Create?appId=1&locale=en-AU&redirect=https://www.myherbalife.com/en-AU/";

export default function BusinessOpportunityForm({ registrationType }: { registrationType: string }) {
  const [showPopup, setShowPopup] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState("");

  const getTypeLabel = () => "Independent Herbalife Member";

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setIsSubmitting(true);
    setSubmitError("");
    const form = e.currentTarget;
    const formData = new FormData(form);
    const data = Object.fromEntries(formData.entries());

    try {
      const response = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      if (response.ok) {
        trackFormSubmission("member_registration");
        trackOpenAILeadCreated();
        setShowPopup(true);
        form.reset();
      } else {
        setSubmitError("Something went wrong. Please try again or email us directly.");
      }
    } catch {
      setSubmitError("Network error. Please try again or email us directly at leffleryd@gmail.com");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <>
      {/* Contact Form */}
      <section className="pb-16 bg-white">
        <div className="max-w-xl mx-auto px-4">
          <form className="bg-gray-50 rounded-2xl p-8 border border-gray-100 shadow-sm" onSubmit={handleSubmit}>
            <input type="hidden" name="_subject" value="New Member Registration Enquiry – Lose Weight Today" />
            <input type="hidden" name="_captcha" value="false" />
            <input type="hidden" name="type" value="Member Registration Request" />
            <input type="text" name="_honey" style={{ display: "none" }} />

            {registrationType && (
              <div className="bg-green-50 border border-green-200 rounded-lg px-4 py-3 mb-6 text-center text-sm">
                Registering as: <strong className="text-herbalife-green">{getTypeLabel()}</strong>
              </div>
            )}

            <div className="mb-5">
              <label htmlFor="name" className="block text-sm font-semibold text-gray-900 mb-1.5">Name</label>
              <input
                type="text"
                id="name"
                name="name"
                required
                placeholder="Your full name"
                autoComplete="name"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-herbalife-green focus:border-transparent text-sm"
              />
            </div>

            <div className="mb-5">
              <label htmlFor="email" className="block text-sm font-semibold text-gray-900 mb-1.5">Email</label>
              <input
                type="email"
                id="email"
                name="email"
                required
                placeholder="your@email.com"
                autoComplete="email"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-herbalife-green focus:border-transparent text-sm"
              />
            </div>

            <div className="mb-6">
              <label htmlFor="message" className="block text-sm font-semibold text-gray-900 mb-1.5">Message</label>
              <textarea
                id="message"
                name="message"
                required
                placeholder={
                  registrationType === "preferred"
                    ? "I'd like to become a Preferred Customer and enjoy 25% discounts..."
                    : registrationType === "member"
                    ? "I'm interested in becoming an Independent Herbalife Member..."
                    : "Tell us about your wellness goals or questions..."
                }
                rows={5}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-herbalife-green focus:border-transparent text-sm resize-y"
              />
            </div>

            {submitError && (
              <p className="text-red-600 text-sm mb-4">{submitError}</p>
            )}

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full bg-herbalife-green hover:bg-green-700 text-white py-3 rounded-full font-semibold text-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isSubmitting ? "SENDING..." : "SEND"}
            </button>
          </form>
        </div>
      </section>

      {/* Sponsor Details Popup */}
      {showPopup && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4" onClick={() => setShowPopup(false)}>
          <div className="bg-white rounded-2xl p-8 max-w-md w-full shadow-2xl relative" onClick={(e) => e.stopPropagation()}>
            <button
              className="absolute top-4 right-4 text-gray-400 hover:text-gray-600 text-2xl"
              onClick={() => setShowPopup(false)}
              aria-label="Close"
            >
              &times;
            </button>
            <h2 className="font-heading text-2xl font-bold text-gray-900 mb-2 text-center">Thank You!</h2>
            <p className="text-gray-600 text-sm text-center mb-6">
              Your message has been sent. You will need the following information
              to complete your {getTypeLabel()} registration:
            </p>
            <div className="bg-green-50 rounded-xl p-5 mb-6">
              <h3 className="font-heading font-semibold text-herbalife-green mb-3">Copy My Details</h3>
              <ul className="text-sm text-gray-700 space-y-2">
                <li><strong>Sponsor Name:</strong> Jaffa Leffler</li>
                <li><strong>Sponsor ID:</strong> 05458162C</li>
                <li><strong>Last Name (3 letters):</strong> LEF</li>
                <li><strong>Purchased Herbalife Member Pack from Sponsor?</strong> NO</li>
              </ul>
            </div>
            <div className="flex flex-col gap-3">
              <button
                type="button"
                className="w-full border-2 border-herbalife-green text-herbalife-green hover:bg-herbalife-green hover:text-white py-3 rounded-full font-semibold transition-colors text-sm"
                onClick={() => {
                  trackDownload("sponsor-details.txt");
                  const text =
                    "Sponsor Details for Herbalife Registration\n" +
                    "==========================================\n\n" +
                    "Sponsor Name: Jaffa Leffler\n" +
                    "Sponsor ID: 05458162C\n" +
                    "Last Name (3 letters): LEF\n" +
                    "Purchased Herbalife Member Pack from Sponsor? NO\n";
                  const blob = new Blob([text], { type: "text/plain" });
                  const url = URL.createObjectURL(blob);
                  const a = document.createElement("a");
                  a.href = url;
                  a.download = "sponsor-details.txt";
                  a.click();
                  URL.revokeObjectURL(url);
                }}
              >
                Download These Details
              </button>
              <a
                href={signUpUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="w-full bg-herbalife-green hover:bg-green-700 text-white py-3 rounded-full font-semibold transition-colors text-center text-sm"
                onClick={() => trackBusinessOpportunitySignup()}
              >
                Sign Up Now
              </a>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
