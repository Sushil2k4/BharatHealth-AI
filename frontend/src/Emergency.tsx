import { demo as publicEdition } from "#edition";
const live = import.meta.env.MODE === "hosted";
const demo = publicEdition && !live;
import { PhoneCall, TriangleAlert } from "lucide-react";
import type { Answer } from "./api";

const labels = {
  en: ["Possible medical emergency", "Call 112 in India"],
  hi: ["यह आपात स्थिति हो सकती है", "भारत में 112 पर कॉल करें"],
  hinglish: ["Abhi madad lein", "112 par call karein"],
  ta: ["மருத்துவ அவசரநிலையாக இருக்கலாம்", "இந்தியாவில் 112 அழைக்கவும்"],
};
export function Emergency({ r }: { r: Answer }) {
  const [title, call] = labels[r.language];
  return (
    <section
      lang={r.language === "hinglish" ? "hi-Latn" : r.language}
      className="reply emergency"
      role="alert"
      aria-atomic="true"
    >
      {demo && (
        <p>
          <strong>Simulated emergency · Recorded response</strong>
          <br />
          This demo cannot assess you. The link below opens a real emergency
          number.
        </p>
      )}
      <h2>
        <TriangleAlert aria-hidden />
        {title}
      </h2>
      <p>{r.text}</p>
      {live && <p>Outside India, contact your local emergency number.</p>}
      <a href="tel:112">
        <PhoneCall size={19} aria-hidden />
        {call}
      </a>
    </section>
  );
}
