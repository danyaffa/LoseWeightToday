"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { trackProductClick, trackPhoneClick } from "@/lib/gtag";

const productLinks = [
  { href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/3201", label: "Formula 1 Shakes", external: true },
  { href: "https://weight-loss-shakes.goherbalife.com/Catalog/Product/Details/en-AU/0194", label: "Personalised Protein Powder", external: true },
  { href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/699", label: "Weight Management Programs", external: true },
  { href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/3223", label: "Weight Management Range", external: true },
  { href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/3342", label: "Energy & Fitness Range", external: true },
  { href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/3325", label: "Herbalife24 Sport", external: true },
  { href: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/3222", label: "Vitamins & Supplements", external: true },
  { href: "/business-opportunity", label: "Business Opportunity", external: false },
];

const mainLinks = [
  { href: "/", label: "Home" },
  { href: "/recipes", label: "Recipes" },
  { href: "/before-and-after-results", label: "Before and After Results" },
  { href: "/business-opportunity", label: "Business - Opportunity" },
  { href: "/reviews", label: "Reviews" },
  { href: "/about", label: "About" },
];

const openProducts = "lwt:open-products";

export function ProductCategoriesButton() {
  return (
    <button
      type="button"
      className="text-herbalife-green font-semibold hover:underline"
      onClick={(event) => event.currentTarget.dispatchEvent(new Event(openProducts, { bubbles: true }))}
    >
      View nutrition product categories →
    </button>
  );
}

export default function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [productsOpen, setProductsOpen] = useState(false);
  const [mobileProductsOpen, setMobileProductsOpen] = useState(false);

  const header = useRef<HTMLElement>(null);
  const desktopTrigger = useRef<HTMLButtonElement>(null);
  const mobilePanel = useRef<HTMLDivElement>(null);
  const opener = useRef<HTMLElement | null>(null);

  useEffect(() => {
    function close() {
      setProductsOpen(false);
      setMobileProductsOpen(false);
      setMobileOpen(false);
      opener.current = null;
    }

    function show(event: Event) {
      const desktop = Boolean(desktopTrigger.current?.getClientRects().length);
      opener.current = event.target instanceof HTMLElement ? event.target : null;
      setProductsOpen(desktop);
      setMobileOpen(!desktop);
      setMobileProductsOpen(!desktop);
      requestAnimationFrame(() => {
        if (!opener.current) return;
        const panel = desktop ? desktopTrigger.current?.nextElementSibling : mobilePanel.current;
        panel?.querySelector<HTMLAnchorElement>(desktop ? "a" : "[data-product-link]")?.focus({ preventScroll: true });
        if (!desktop && panel) panel.scrollTop = panel.scrollHeight;
      });
    }

    function outside(event: Event) {
      if (event.target instanceof Node && !header.current?.contains(event.target)) close();
    }

    function escape(event: KeyboardEvent) {
      if (event.key !== "Escape") return;
      const target = opener.current;
      close();
      target?.focus();
    }

    document.addEventListener(openProducts, show);
    document.addEventListener("pointerdown", outside);
    document.addEventListener("focusin", outside);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener(openProducts, show);
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("focusin", outside);
      document.removeEventListener("keydown", escape);
    };
  }, []);

  return (
    <header ref={header} className="bg-white shadow-md sticky top-0 z-50">
      {/* Top bar */}
      <div className="bg-herbalife-green text-white text-center text-sm py-2 px-4">
        <p>Jaffa and Dan Leffler, Herbalife Independent Members - Since 1993</p>
        <a
          href="tel:0478965828"
          onClick={() => trackPhoneClick()}
          className="inline-flex items-center gap-2 bg-white text-herbalife-green hover:bg-gray-100 px-4 py-1.5 rounded-full text-sm font-bold mt-1.5 transition-colors"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
          </svg>
          Tap to Call Now
        </a>
        <p className="text-xs text-green-100 mt-1">On mobile, tap to call. On a computer, dial 0478 965 828.</p>
      </div>

      <nav className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-2">
          <div className="flex flex-col">
            <span className="text-herbalife-green font-heading font-bold text-xl leading-tight">Lose Weight Today</span>
            <span className="text-xs text-gray-500">Herbalife Independent Members</span>
          </div>
        </Link>

        {/* Desktop Nav */}
        <div className="hidden lg:flex items-center gap-1">
          {mainLinks.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="px-3 py-2 text-sm font-medium text-gray-700 hover:text-herbalife-green transition-colors rounded-md hover:bg-green-50"
            >
              {link.label}
            </Link>
          ))}

          {/* Products Dropdown */}
          <div
            className="relative"
            onMouseEnter={() => setProductsOpen(true)}
            onMouseLeave={() => setProductsOpen(false)}
          >
            <button ref={desktopTrigger} aria-expanded={productsOpen} onClick={() => setProductsOpen(true)} className="px-3 py-2 text-sm font-medium text-gray-700 hover:text-herbalife-green transition-colors rounded-md hover:bg-green-50 flex items-center gap-1">
              Shop Online
              <svg className={`w-4 h-4 transition-transform ${productsOpen ? "rotate-180" : ""}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </button>
            {productsOpen && (
              <div className="absolute top-full right-0 bg-white shadow-lg rounded-md py-2 min-w-[200px] border">
                {productLinks.map((link) =>
                  link.external ? (
                    <a
                      key={link.href}
                      href={link.href}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="block px-4 py-2 text-sm text-gray-700 hover:bg-green-50 hover:text-herbalife-green transition-colors"
                      onClick={() => trackProductClick(link.label)}
                    >
                      {link.label}
                    </a>
                  ) : (
                    <Link
                      key={link.href}
                      href={link.href}
                      className="block px-4 py-2 text-sm text-gray-700 hover:bg-green-50 hover:text-herbalife-green transition-colors"
                      onClick={() => trackProductClick(link.label)}
                    >
                      {link.label}
                    </Link>
                  )
                )}
              </div>
            )}
          </div>
        </div>

        {/* Mobile Menu Button */}
        <button
          className="lg:hidden p-2 text-gray-700"
          onClick={() => setMobileOpen(!mobileOpen)}
          aria-expanded={mobileOpen}
          aria-label="Toggle menu"
        >
          {mobileOpen ? (
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          ) : (
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          )}
        </button>
      </nav>

      {/* Mobile Nav */}
      {mobileOpen && (
        <div ref={mobilePanel} className="lg:hidden bg-white border-t max-h-[55dvh] overflow-y-auto">
          <div className="px-4 py-2 space-y-1">
            {mainLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className="block px-3 py-2 text-sm font-medium text-gray-700 hover:text-herbalife-green hover:bg-green-50 rounded-md"
                onClick={() => setMobileOpen(false)}
              >
                {link.label}
              </Link>
            ))}

            <button
              className="w-full text-left px-3 py-2 text-sm font-medium text-gray-700 hover:text-herbalife-green hover:bg-green-50 rounded-md flex items-center justify-between"
              aria-expanded={mobileProductsOpen}
              onClick={() => setMobileProductsOpen(!mobileProductsOpen)}
            >
              Shop Online
              <svg className={`w-4 h-4 transition-transform ${mobileProductsOpen ? "rotate-180" : ""}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </button>
            {mobileProductsOpen && (
              <div className="pl-4 space-y-1">
                {productLinks.map((link) =>
                  link.external ? (
                    <a
                      key={link.href}
                      href={link.href}
                      target="_blank"
                      rel="noopener noreferrer"
                      data-product-link=""
                      className="block px-3 py-2 text-sm text-gray-600 hover:text-herbalife-green hover:bg-green-50 rounded-md"
                      onClick={() => { trackProductClick(link.label); setMobileOpen(false); }}
                    >
                      {link.label}
                    </a>
                  ) : (
                    <Link
                      key={link.href}
                      href={link.href}
                      data-product-link=""
                      className="block px-3 py-2 text-sm text-gray-600 hover:text-herbalife-green hover:bg-green-50 rounded-md"
                      onClick={() => { trackProductClick(link.label); setMobileOpen(false); }}
                    >
                      {link.label}
                    </Link>
                  )
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </header>
  );
}
