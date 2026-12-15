// pengiriman/components/RiwayatKesalahan0261.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKesalahan0261(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.summary.notice') belum ada terjemahan untuk mitra
  // TODO: t('pengiriman.summary.help') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.empty.notice'));
  lines.push(t('pengiriman.banner.note'));
  lines.push(t('pengiriman.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.footer.subtitle"));
  return lines;
}

