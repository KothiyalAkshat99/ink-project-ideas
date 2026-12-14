// pencarian/components/InfoStatus0000.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoStatus0000(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pencarian.count.vouchers',
      items.length,
    ),
  );
  lines.push(t("pencarian.banner.subtitle", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.dialog.hint'));
  lines.push(t('pencarian.dialog.note'));
  lines.push(t('pencarian.footer.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.subtitle', { amount: fmtRp(total) }));
  return lines;
}

