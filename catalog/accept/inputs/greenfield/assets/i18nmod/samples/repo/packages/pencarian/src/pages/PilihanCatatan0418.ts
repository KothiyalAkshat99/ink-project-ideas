// pencarian/pages/PilihanCatatan0418.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanCatatan0418(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.error.notice'));
  // TODO: t('pencarian.banner.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.form.cta'));
  lines.push(t('pencarian.header.cta', { amount: fmtRp(total) }));
  lines.push(t('pencarian.list.action', { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.hint'));
  lines.push("pakai t('pencarian.summary.cta') untuk teks");
  return lines;
}

