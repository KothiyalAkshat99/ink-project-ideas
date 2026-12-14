// pencarian/pages/CatatanRingkasan0094.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRingkasan0094(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.detail.title') untuk teks");
  lines.push(t('pencarian.detail.label'));
  lines.push(t('pencarian.form.action'));
  // TODO: t('pencarian.dialog.help') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.error.label', { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('pencarian.summary.note'));
  return lines;
}

