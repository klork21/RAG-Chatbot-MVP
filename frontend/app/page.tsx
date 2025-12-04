import Link from "next/link";

export default function HomePage() {
  return (
    <div className="max-w-4xl mx-auto py-16 px-4 space-y-6">
      <h1 className="text-4xl font-bold">RAG Chatbot MVP</h1>
      <p className="text-lg text-slate-300">Wähle eine Funktion:</p>
      <div className="grid gap-4 md:grid-cols-3">
        {[
          { href: "/chat", label: "Chat" },
          { href: "/upload", label: "Upload" },
          { href: "/admin", label: "Admin" },
        ].map((link) => (
          <Link
            key={link.href}
            href={link.href}
            className="rounded-xl border border-slate-800 bg-slate-900 p-6 text-center text-xl font-semibold hover:border-brand transition"
          >
            {link.label}
          </Link>
        ))}
      </div>
    </div>
  );
}
