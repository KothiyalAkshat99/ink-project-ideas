// toko/components/StatusDialog0381.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDialog0381(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("toko.summary.note"));
  lines.push(
    tp(
      'toko.count.orders',
      items.length,
    ),
  );
  lines.push(t('toko.error.hint'));
  lines.push(t("toko.dialog.notice", { amount: fmtRp(total) }));
  lines.push(t('toko.error.cta'));
  lines.push(t('toko.detail.subtitle'));
  return lines;
}

