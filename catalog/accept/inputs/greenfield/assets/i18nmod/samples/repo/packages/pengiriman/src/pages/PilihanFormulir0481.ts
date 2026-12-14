// pengiriman/pages/PilihanFormulir0481.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFormulir0481(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.note'));
  lines.push(t('pengiriman.empty.caption'));
  lines.push(t('pengiriman.detail.title', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.cta'));
  lines.push(t("pengiriman.dialog.note"));
  lines.push(t('pengiriman.footer.hint'));
  lines.push(t('pengiriman.empty.help'));
  return lines;
}

