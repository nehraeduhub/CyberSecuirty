// Policy text. Read it, change what doesn't match how you work, and update the date.
{
const date = "<p class=\"date\">Last updated 23 December 2026</p>";
window.POLICIES = [
  { id: "privacy", tab: "Privacy", title: "Privacy policy", body: date + `
<h3>On this website</h3><p>We don’t use advertising or analytics cookies. What you type in the quote form stays in your browser tab until you close it. It reaches us only when you send the message on WhatsApp.</p>
<h3>What we receive</h3><p>When you contact us we receive your phone number, WhatsApp name, message and any photos you send. For a repair we also record your drone’s model and serial number, and your return address if we ship it.</p>
<h3>How we use it</h3><p>We use these details to quote, repair, return your drone and handle warranty questions. We don’t sell them. We share only what is needed with a courier or parts supplier, or where the law requires it.</p>
<h3>Photos, videos and flight records</h3><p>Please remove your memory card before you hand over the drone. We open flight records or files only when needed to find a fault.</p>
<h3>Your choices</h3><p>Ask us on WhatsApp to see, correct or delete your details. We may need to keep invoices for tax. Messages also pass through WhatsApp, which has its own privacy policy.</p>` },
  { id: "terms", tab: "Repair terms", title: "Repair terms", body: date + `
<h3>Quotes</h3><p>A quote from photos is an estimate. After inspection we send a final price. We don’t start a paid repair until you approve it. If we find more damage, we stop and ask you again.</p>
<h3>Repair time</h3><p>We give you an expected date with the final quote. It can change if a part is delayed, and we’ll tell you if it does.</p>
<h3>Parts</h3><p>We tell you before the repair whether a part is new original, used original or a compatible part.</p>
<h3>Water and heavy crash damage</h3><p>These drones can have hidden faults that appear later, even after a careful repair. We’ll tell you about known risks before you decide.</p>
<h3>DJI warranty</h3><p>We are independent from DJI. A repair by us can affect a DJI warranty or DJI Care plan, so check with DJI first if you have one.</p>
<h3>Flying after repair</h3><p>Check the drone and make a short, low test flight in an open area. You are responsible for safe flying and for following local drone rules.</p>
<h3>Collection</h3><p>We’ll message you when the drone is ready. If you can’t collect it soon, tell us so we can agree a date.</p>` },
  { id: "warranty", tab: "Warranty", title: "Repair warranty", body: date + `
<h3>What is covered</h3><p>The parts we fit and the work we do are covered for the period written on your invoice. If the same fault returns in that time, we inspect it and put our work right.</p>
<h3>What is not covered</h3><ul><li>New crashes, water, sand or misuse</li><li>Parts we didn’t repair or replace</li><li>Drones opened or repaired by someone else after our repair</li><li>Normal wear, such as propellers and battery ageing</li></ul>
<h3>Make a claim</h3><p>Message us on WhatsApp with your invoice, a description and a short video of the fault. Stop flying the drone until we’ve checked it.</p>
<p>This doesn’t reduce any rights you have under consumer law.</p>` },
  { id: "refunds", tab: "Refunds", title: "Cancellations and refunds", body: date + `
<h3>Before you approve</h3><p>You can decline a quote and take your drone back. If an inspection fee applies, we tell you before you hand the drone over.</p>
<h3>After you approve</h3><p>Message us as soon as possible. If work hasn’t started and no parts are ordered, we cancel and refund what you paid for the repair. Otherwise we may deduct work already done and parts we can’t return.</p>
<h3>If we can’t repair it</h3><p>You don’t pay for a repair we couldn’t complete. We explain what we found and return the drone.</p>
<h3>How refunds are paid</h3><p>We send refunds to the payment method you used. Your bank decides how long it takes to appear.</p>` },
  { id: "shipping", tab: "Shipping", title: "Shipping and batteries", body: date + `
<h3>Before you send</h3><p>Message us first so we can confirm the address and expect your parcel. Remove the memory card, take photos of the drone and pad the box well.</p>
<h3>Batteries</h3><p>Lithium batteries are restricted goods. Ask us and your courier before you include one. Never post a swollen, wet or damaged battery.</p>
<h3>Costs and tracking</h3><p>We agree shipping costs with you before the repair. Please use a tracked and insured service.</p>
<h3>Damage on the way</h3><p>We photograph parcels when they arrive and tell you about any new damage. If your repaired drone arrives damaged, keep the packaging and message us with photos straight away.</p>` }
];
}
