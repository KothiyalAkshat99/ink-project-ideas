// akun/pages/RingkasanKartu0049.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKartu0049(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('akun.count.photos', items.length));
  lines.push(t ('akun.footer.title'));
  lines.push(t("akun.form.label", { amount: fmtRp(total) }));
  lines.push(tp('akun.count.reviews', items.length));
  return lines;
}

