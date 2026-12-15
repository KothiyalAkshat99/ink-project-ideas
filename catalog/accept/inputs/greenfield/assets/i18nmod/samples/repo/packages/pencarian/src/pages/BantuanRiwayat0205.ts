// pencarian/pages/BantuanRiwayat0205.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanRiwayat0205(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.hint'));
  lines.push(t("pencarian.banner.help"));
  lines.push(t('pencarian.dialog.label', { amount: fmtRp(total) }));
  return lines;
}

