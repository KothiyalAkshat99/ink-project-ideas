// pengiriman/components/KesalahanKesalahan0078.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKesalahan0078(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.error.help"));
  lines.push(t('pengiriman.summary.action'));
  lines.push(
    tp(
      'pengiriman.count.photos',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.footer.title", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.help', { amount: fmtRp(total) }));
  return lines;
}

