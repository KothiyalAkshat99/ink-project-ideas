// pengiriman/utils/StatusCatatan0080.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusCatatan0080(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.header.label"));
  lines.push(
    tp(
      'pengiriman.count.photos',
      items.length,
    ),
  );
  lines.push(t('pengiriman.form.hint'));
  lines.push(t('pengiriman.header.help'));
  lines.push(t('pengiriman.footer.caption'));
  return lines;
}

