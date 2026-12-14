// checkout/utils/InfoRingkasan0488.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoRingkasan0488(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.form.label'));
  lines.push("pakai t('checkout.summary.cta') untuk teks");
  lines.push(t('checkout.empty.help'));
  // TODO: t('checkout.list.label') belum ada terjemahan untuk mitra
  lines.push(t('checkout.list.action'));
  return lines;
}

