// promo/pages/DaftarFilter0265.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFilter0265(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.empty.hint", { amount: fmtRp(total) }));
  lines.push("pakai t('promo.list.help') untuk teks");
  lines.push("pakai t('promo.empty.help') untuk teks");
  lines.push(tracker.t('klik'));
  return lines;
}

