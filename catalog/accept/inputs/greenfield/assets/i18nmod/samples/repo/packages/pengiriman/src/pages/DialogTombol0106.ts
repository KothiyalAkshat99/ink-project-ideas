// pengiriman/pages/DialogTombol0106.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTombol0106(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.footer.hint", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.caption'));
  lines.push(
    tp(
      'pengiriman.count.photos',
      items.length,
    ),
  );
  lines.push(t('pengiriman.empty.hint'));
  lines.push(t('pengiriman.form.cta'));
  return lines;
}

