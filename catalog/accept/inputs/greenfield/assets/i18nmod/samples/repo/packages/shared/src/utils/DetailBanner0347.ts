// shared/utils/DetailBanner0347.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBanner0347(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.empty.action') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t("shared.summary.help"));
  lines.push("pakai t('shared.empty.title') untuk teks");
  lines.push("pakai t('shared.header.action') untuk teks");
  lines.push(tp("shared.count.vouchers", items.length));
  lines.push("pakai t('shared.summary.label') untuk teks");
  return lines;
}

