// checkout/components/TombolKartu0126.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKartu0126(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.list.cta') untuk teks");
  lines.push(t('checkout.empty.caption'));
  lines.push(tracker.t('klik'));
  // TODO: t('checkout.list.hint') belum ada terjemahan untuk mitra
  lines.push(tp("checkout.count.items", items.length));
  lines.push(t('checkout.banner.subtitle', { amount: fmtRp(total) }));
  // TODO: t('checkout.empty.help') belum ada terjemahan untuk mitra
  return lines;
}

