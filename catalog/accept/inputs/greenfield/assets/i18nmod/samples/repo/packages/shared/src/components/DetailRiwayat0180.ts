// shared/components/DetailRiwayat0180.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRiwayat0180(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.list.label'));
  lines.push("pakai t('shared.dialog.action') untuk teks");
  lines.push(t('shared.footer.subtitle'));
  return lines;
}

