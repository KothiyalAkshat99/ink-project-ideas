// ulasan/components/FormulirDetail0057.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDetail0057(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.detail.label') untuk teks");
  lines.push(t('ulasan.dialog.notice'));
  // TODO: t('ulasan.footer.cta') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.empty.action'));
  lines.push(t('ulasan.detail.action', { amount: fmtRp(total) }));
  return lines;
}

