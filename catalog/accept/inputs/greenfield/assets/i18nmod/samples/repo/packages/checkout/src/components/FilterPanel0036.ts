// checkout/components/FilterPanel0036.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPanel0036(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.banner.action", { amount: fmtRp(total) }));
  lines.push(t('checkout.summary.label'));
  // TODO: t('checkout.summary.note') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'checkout.count.stores',
      items.length,
    ),
  );
  lines.push(t('checkout.error.hint'));
  lines.push("pakai t('checkout.dialog.notice') untuk teks");
  return lines;
}

