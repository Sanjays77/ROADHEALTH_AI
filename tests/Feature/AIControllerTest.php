<?php

namespace Tests\Feature;

use App\Models\User;
use App\Models\RoadAnalysis;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Storage;
use Tests\TestCase;

class AIControllerTest extends TestCase
{
    use RefreshDatabase;

    /**
     * Test successful road analysis upload and save.
     */
    public function test_road_analysis_successful_upload(): void
    {
        Storage::fake('public');

        $user = User::create([
            'name' => 'Test User',
            'email' => 'test@roadhealth.ai',
            'password' => bcrypt('password'),
            'role' => 'citizen',
            'territory' => 'Delhi Municipal',
            'status' => 'approved'
        ]);

        // Fake the Python API endpoint for analysis
        Http::fake([
            'http://127.0.0.1:8001/analyze' => Http::response([
                'condition' => 'Poor',
                'pci_score' => 45,
                'severity' => 'Medium',
                'recommended_action' => 'Fill cracks and resurface.',
                'detections' => [
                    ['label' => 'alligator_crack', 'confidence' => 0.85, 'count' => 3]
                ],
                'mode' => 'live (gemini-3.5-flash)',
                'total_defects' => 3
            ], 200)
        ]);

        $image = UploadedFile::fake()->createWithContent('road_defect.jpg', str_repeat('A', 100 * 1024));

        $response = $this->actingAs($user)->post(route('analyze'), [
            'road_image' => $image,
            'location' => 'Main Street, Delhi',
            'latitude' => 28.6139,
            'longitude' => 77.2090,
            'json' => 1
        ]);

        $response->assertStatus(200);

        // Check if database has the analysis record
        $this->assertDatabaseHas('road_analyses', [
            'location' => 'Main Street, Delhi',
            'condition' => 'Poor',
            'pci_score' => 45,
            'severity' => 'Medium',
            'latitude' => 28.6139,
            'longitude' => 77.2090,
            'user_id' => $user->id,
        ]);

        // Verify the file was stored
        $analysis = RoadAnalysis::first();
        Storage::disk('public')->assertExists($analysis->image_path);
    }

    /**
     * Test chat proxy route.
     */
    public function test_chat_proxy_route(): void
    {
        $user = User::create([
            'name' => 'Test User',
            'email' => 'test@roadhealth.ai',
            'password' => bcrypt('password'),
            'role' => 'citizen',
            'territory' => 'Delhi Municipal',
            'status' => 'approved'
        ]);

        // Fake the Python API endpoint for chat
        Http::fake([
            'http://127.0.0.1:8001/chat' => Http::response([
                'response' => 'The PCI score indicates poor condition.'
            ], 200)
        ]);

        $response = $this->actingAs($user)->post(route('chat'), [
            'query' => 'What does my PCI score mean?'
        ]);

        $response->assertStatus(200);
        $response->assertJson([
            'response' => 'The PCI score indicates poor condition.'
        ]);
    }
}
