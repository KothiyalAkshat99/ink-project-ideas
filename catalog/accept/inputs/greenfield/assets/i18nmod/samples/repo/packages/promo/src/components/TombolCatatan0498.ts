// promo/components/TombolCatatan0498.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolCatatan0498(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.list.notice') untuk teks");
  // TODO: t('promo.error.notice') belum ada terjemahan untuk mitra
  lines.push(t('promo.banner.help'));
  return lines;
}

