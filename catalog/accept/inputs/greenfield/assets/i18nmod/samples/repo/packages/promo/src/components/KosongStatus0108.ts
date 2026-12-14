// promo/components/KosongStatus0108.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongStatus0108(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.note'));
  lines.push("pakai t('promo.empty.action') untuk teks");
  lines.push(t('promo.footer.hint', { amount: fmtRp(total) }));
  lines.push("pakai t('promo.footer.notice') untuk teks");
  lines.push(t('promo.error.hint'));
  // TODO: t('promo.footer.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.subtitle', { amount: fmtRp(total) }));
  return lines;
}

