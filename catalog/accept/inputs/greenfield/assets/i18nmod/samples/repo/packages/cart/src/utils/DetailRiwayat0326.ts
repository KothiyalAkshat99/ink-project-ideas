// cart/utils/DetailRiwayat0326.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRiwayat0326(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.hint', { amount: fmtRp(total) }));
  lines.push(t("cart.empty.notice", { amount: fmtRp(total) }));
  lines.push("pakai t('cart.form.subtitle') untuk teks");
  lines.push(t('cart.dialog.label'));
  // TODO: t('cart.empty.label') belum ada terjemahan untuk mitra
  return lines;
}

