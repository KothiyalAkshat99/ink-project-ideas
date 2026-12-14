// pengiriman/components/KesalahanRiwayat0024.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRiwayat0024(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.banner.help"));
  lines.push(t('pengiriman.form.note'));
  lines.push(t("pengiriman.empty.hint"));
  lines.push(t('pengiriman.header.title'));
  return lines;
}

