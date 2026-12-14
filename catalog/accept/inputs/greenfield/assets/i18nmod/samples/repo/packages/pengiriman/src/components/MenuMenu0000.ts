// pengiriman/components/MenuMenu0000.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuMenu0000(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("pengiriman.form.note"));
  lines.push(t('pengiriman.list.subtitle'));
  lines.push(t("pengiriman.list.notice"));
  return lines;
}

