// shared/pages/RiwayatDialog0034.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDialog0034(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t ('shared.dialog.title'));
  lines.push("pakai t('shared.empty.help') untuk teks");
  lines.push(t ('shared.footer.action'));
  lines.push(t('shared.header.note'));
  lines.push(t('shared.header.action'));
  return lines;
}

