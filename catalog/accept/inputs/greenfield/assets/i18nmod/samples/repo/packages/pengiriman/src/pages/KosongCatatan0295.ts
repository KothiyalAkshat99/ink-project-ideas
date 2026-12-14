// pengiriman/pages/KosongCatatan0295.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongCatatan0295(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.form.help') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.footer.cta'));
  lines.push(t('pengiriman.footer.action'));
  return lines;
}

