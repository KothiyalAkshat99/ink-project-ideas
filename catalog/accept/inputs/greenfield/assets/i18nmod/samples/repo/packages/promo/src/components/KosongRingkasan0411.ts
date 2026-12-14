// promo/components/KosongRingkasan0411.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongRingkasan0411(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.error.cta') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.help', { amount: fmtRp(total) }));
  lines.push("pakai t('promo.footer.note') untuk teks");
  lines.push(t('promo.footer.caption', { amount: fmtRp(total) }));
  lines.push(t('promo.banner.title'));
  lines.push(t('promo.error.notice', { amount: fmtRp(total) }));
  return lines;
}

