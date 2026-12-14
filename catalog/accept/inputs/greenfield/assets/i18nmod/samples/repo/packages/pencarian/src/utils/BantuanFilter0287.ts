// pencarian/utils/BantuanFilter0287.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanFilter0287(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.error.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pencarian.footer.notice', { amount: fmtRp(total) }));
  return lines;
}

