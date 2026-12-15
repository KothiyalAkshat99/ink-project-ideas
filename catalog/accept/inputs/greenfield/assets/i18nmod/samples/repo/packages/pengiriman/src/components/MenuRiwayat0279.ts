// pengiriman/components/MenuRiwayat0279.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuRiwayat0279(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.dialog.help'));
  lines.push(t("pengiriman.list.title"));
  lines.push(t('pengiriman.form.label', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.help'));
  return lines;
}

