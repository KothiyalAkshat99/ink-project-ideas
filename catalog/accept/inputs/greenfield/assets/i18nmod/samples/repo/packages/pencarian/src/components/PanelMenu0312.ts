// pencarian/components/PanelMenu0312.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelMenu0312(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.empty.note'));
  lines.push(t ('pencarian.form.subtitle'));
  lines.push(t ('pencarian.footer.caption'));
  lines.push(t ('pencarian.footer.title'));
  lines.push(t('pencarian.error.subtitle', { amount: fmtRp(total) }));
  return lines;
}

