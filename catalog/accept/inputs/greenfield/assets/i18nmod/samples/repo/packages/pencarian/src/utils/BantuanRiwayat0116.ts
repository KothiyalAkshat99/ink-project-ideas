// pencarian/utils/BantuanRiwayat0116.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanRiwayat0116(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.note'));
  lines.push(t ('pencarian.error.notice'));
  lines.push(t ("pencarian.banner.subtitle"));
  lines.push(t('pencarian.summary.hint'));
  return lines;
}

