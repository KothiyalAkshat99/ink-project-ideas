// toko/pages/DialogKesalahan0058.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKesalahan0058(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.notice'));
  lines.push(t('toko.detail.cta', { amount: fmtRp(total) }));
  lines.push(t('toko.detail.subtitle', { amount: fmtRp(total) }));
  return lines;
}

