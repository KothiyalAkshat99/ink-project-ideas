// checkout/components/BantuanCatatan0426.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanCatatan0426(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.summary.note'));
  lines.push(t('checkout.detail.hint'));
  lines.push(t('checkout.header.title'));
  // TODO: t('checkout.footer.help') belum ada terjemahan untuk mitra
  return lines;
}

